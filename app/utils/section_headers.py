"""Canonical resume section names mapped to header variants seen in the wild.

The section detector scans each line; if it (case-insensitively) matches
one of these aliases, that line is treated as the start of a new section.
"""

SECTION_ALIASES = {
    "education": ["education", "academic background", "academic qualifications"],
    "experience": [
        "experience",
        "work experience",
        "professional experience",
        "employment history",
        "internship",
        "internships",
    ],
    "projects": ["projects", "academic projects", "personal projects"],
    "skills": [
        "skills",
        "technical skills",
        "skills summary",
        "core competencies",
        "key skills",
    ],
    "certifications": ["certifications", "certificates", "licenses & certifications"],
    "achievements": [
        "achievements",
        "awards",
        "honors",
        "honors & awards",
        "accomplishments",
    ],
    "summary": ["summary", "objective", "profile", "career objective", "about me"],
}


def find_section_for_line(line: str):
    """Return the canonical section name if `line` looks like a section header."""
    normalized = line.strip().lower().rstrip(":")
    if not normalized or len(normalized) > 40:
        return None
    for canonical, aliases in SECTION_ALIASES.items():
        if normalized in aliases:
            return canonical
    return None
