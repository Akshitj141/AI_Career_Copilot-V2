"""Rule-based resume parser.

Approach (deliberately simple / explainable for an interview):
1. Clean the raw text.
2. Walk line-by-line, using `section_headers` to detect where each
   canonical section (education, experience, projects, ...) starts.
3. Bucket every line into the section it falls under until the next
   header is found.
4. Pull contact info out with regexes anywhere in the whole document.
5. Extract achievements as a bullet list, skills via `skill_service`.
6. Split each section's text into "entries" (one per project/job) — see
   `_split_into_entries` for why this needs two different strategies.

This is a heuristic parser, not a full NLP pipeline — good enough for
well-formatted resumes and easy to reason about/debug in a demo.
"""

import re

from app.models.resume_model import (
    ResumeData,
    ContactInfo,
    Education,
    Experience,
    Project,
    Certification,
)
from app.utils.text_cleaner import clean_text, split_lines
from app.utils.section_headers import find_section_for_line
from app.utils.regex_patterns import (
    EMAIL_REGEX,
    PHONE_REGEX,
    LINKEDIN_REGEX,
    GITHUB_REGEX,
    NAME_LINE_MAX_WORDS,
)
from app.services.skill_service import extract_skills


def _extract_contact_info(raw_text: str, lines: list) -> ContactInfo:
    email_match = EMAIL_REGEX.search(raw_text)
    linkedin_match = LINKEDIN_REGEX.search(raw_text)
    github_match = GITHUB_REGEX.search(raw_text)

    phone_match = None
    for line in lines[:15]:  # phone usually appears near the top
        m = PHONE_REGEX.search(line)
        if m and len(re_digits(m.group())) >= 7:
            phone_match = m.group().strip()
            break

    # Heuristic: the name is usually the first short line that isn't
    # contact info.
    name = None
    for line in lines[:5]:
        if EMAIL_REGEX.search(line) or LINKEDIN_REGEX.search(line) or GITHUB_REGEX.search(line):
            continue
        if PHONE_REGEX.search(line) and len(re_digits(line)) >= 7:
            continue
        word_count = len(line.split())
        if 0 < word_count <= NAME_LINE_MAX_WORDS:
            name = line.strip()
            break

    return ContactInfo(
        name=name,
        email=email_match.group() if email_match else None,
        phone=phone_match,
        linkedin=linkedin_match.group() if linkedin_match else None,
        github=github_match.group() if github_match else None,
    )


def re_digits(text: str) -> str:
    return "".join(ch for ch in text if ch.isdigit())


def _bucket_lines_by_section(lines: list) -> dict:
    """Group lines under the canonical section they belong to."""
    sections: dict = {}
    current_section = "summary"
    sections.setdefault(current_section, [])

    for line in lines:
        detected = find_section_for_line(line)
        if detected:
            current_section = detected
            sections.setdefault(current_section, [])
            continue
        sections.setdefault(current_section, []).append(line)

    return sections


def _strip_bullet(line: str) -> str:
    return line.lstrip("-•*").strip()


def _is_bullet_line(line: str) -> bool:
    return line.startswith(("-", "•", "*"))


# Matches a "GitHub ... Tech Stack:" header, tolerant of the stray spaces
# PDF text-extraction sometimes inserts inside words (e.g. "T ech Stack:")
# and of the title being glued directly onto "GitHub" with no space at all
# (e.g. "...DatabaseGitHub").
_TECH_STACK_ANCHOR = re.compile(r"GitHub\s*T\s*ech\s*Stack\s*:", re.IGNORECASE)


def _split_by_tech_stack_anchor(full_text: str) -> list:
    """Split resume text into project/job entries using "Tech Stack:" as
    the anchor for each entry's header.

    This is needed because PDF text extraction sometimes concatenates the
    END of one project's description and the START of the next project's
    title onto the very same physical line, with no newline or bullet
    between them at all. A line-by-line heuristic can never separate
    those — so instead we search for the "GitHub ... Tech Stack:" marker
    (a common pattern on tech resumes: "<Title> GitHub Tech Stack: ...")
    directly inside the flattened text, and walk each match backwards to
    the previous sentence boundary (a period) to recover that entry's
    title, wherever the title happens to sit.
    """
    anchors = [m.start() for m in _TECH_STACK_ANCHOR.finditer(full_text)]
    if not anchors:
        return []

    entry_starts = []
    for anchor in anchors:
        last_period = full_text.rfind(".", 0, anchor)
        start = last_period + 1 if last_period != -1 else 0
        entry_starts.append(start)

    # Dedupe (defensive) and sort, then slice the text between consecutive
    # entry-start boundaries to get each full entry (title + body).
    bounds = sorted(set(entry_starts)) + [len(full_text)]
    entries = []
    for i in range(len(bounds) - 1):
        chunk = full_text[bounds[i] : bounds[i + 1]].strip()
        if chunk:
            entries.append(chunk)
    return entries


def _split_by_bullets_and_capitals(lines: list) -> list:
    """Fallback entry splitter for resumes that DON'T use a "Tech Stack:"
    header pattern. Groups lines using bullet markers + capitalization:

    - Bullet-prefixed lines (-, •, *) always belong to the current entry.
    - A non-bullet line starting with an uppercase letter, appearing
      after the current entry already has at least one bullet, starts a
      new entry (e.g. a plain job/project title with no bullet prefix).
    - Everything else (e.g. a wrapped continuation of the previous
      bullet, often starting with a lowercase letter because the PDF
      broke the sentence mid-clause) is merged into the current entry.
    """
    if not lines:
        return []

    entries: list = []
    current: list = []
    current_has_bullet = False

    def _flush():
        if current:
            entries.append(" ".join(current))

    for line in lines:
        is_bullet = _is_bullet_line(line)
        content = _strip_bullet(line) if is_bullet else line

        if is_bullet:
            current.append(content)
            current_has_bullet = True
            continue

        if not current:
            current = [content]
            continue

        starts_upper = content[0].isupper() if content else False
        if starts_upper and current_has_bullet:
            _flush()
            current = [content]
            current_has_bullet = False
            continue

        current.append(content)

    _flush()
    return entries


def _split_into_entries(lines: list) -> list:
    """Split a section's lines into entries (one per project/job/etc.).

    Tries the "Tech Stack:" anchor strategy first (handles PDFs that
    flatten multiple entries onto one line); falls back to the bullet +
    capitalization heuristic for resumes without that pattern.
    """
    if not lines:
        return []

    # Strip bullet characters before joining, so a bullet marker sitting
    # between "...GitHub" and "Tech Stack:..." (common when each is on
    # its own bulleted line) doesn't break the anchor match.
    full_text = " ".join(_strip_bullet(line) if _is_bullet_line(line) else line for line in lines)
    anchor_entries = _split_by_tech_stack_anchor(full_text)
    if anchor_entries:
        return anchor_entries

    return _split_by_bullets_and_capitals(lines)


def parse_resume(raw_text: str) -> ResumeData:
    cleaned = clean_text(raw_text)
    lines = split_lines(cleaned)

    contact = _extract_contact_info(cleaned, lines)
    sections = _bucket_lines_by_section(lines)

    education = [Education(raw_text=e) for e in _split_into_entries(sections.get("education", []))]
    experience = [Experience(raw_text=e) for e in _split_into_entries(sections.get("experience", []))]
    projects = [Project(raw_text=e) for e in _split_into_entries(sections.get("projects", []))]
    certifications = [
        Certification(raw_text=e) for e in _split_into_entries(sections.get("certifications", []))
    ]
    achievements = sections.get("achievements", [])

    skills = extract_skills(cleaned)

    return ResumeData(
        contact=contact,
        sections={k: "\n".join(v) for k, v in sections.items()},
        education=education,
        experience=experience,
        projects=projects,
        certifications=certifications,
        achievements=achievements,
        skills=skills,
        raw_text=cleaned,
    )