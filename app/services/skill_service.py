"""Hybrid skill extraction.

Strategy:
1. Load the curated `skills_master.json` (canonical skill -> list of aliases).
2. Build a flat alias -> canonical-skill lookup.
3. Try to use spaCy's PhraseMatcher for fast, tokenization-aware matching.
   If spaCy / the language model isn't available in the environment, fall
   back to plain regex word-boundary matching so the app still works.
4. Guard against false positives on short skill names ("C", "R", "Go")
   by requiring them to appear as a fully isolated token (word boundaries)
   rather than as a substring of another word.

This hybrid design is a good talking point in an interview: it shows
you understand both classic NLP tooling (spaCy) and pragmatic fallbacks
for when a dependency might not be present.
"""

import json
import re
from functools import lru_cache
from pathlib import Path
from typing import Dict, List

SKILLS_JSON_PATH = Path(__file__).resolve().parent.parent.parent / "data" / "skills" / "skills_master.json"

# Skills short enough that a naive substring match would create false
# positives (e.g. "C" matching inside "Certificate").
SHORT_SKILLS = {"c", "r", "go"}


@lru_cache
def _load_skills_db() -> Dict[str, List[str]]:
    with open(SKILLS_JSON_PATH, "r", encoding="utf-8") as f:
        raw = json.load(f)

    flat: Dict[str, List[str]] = {}
    for _category, skills in raw.items():
        for canonical, aliases in skills.items():
            flat[canonical] = [canonical.lower()] + [a.lower() for a in aliases]
    return flat


@lru_cache
def _alias_to_canonical() -> Dict[str, str]:
    db = _load_skills_db()
    mapping = {}
    for canonical, aliases in db.items():
        for alias in aliases:
            mapping[alias] = canonical
    return mapping


@lru_cache
def _get_spacy_matcher():
    """Attempt to build a spaCy PhraseMatcher. Returns (nlp, matcher) or (None, None)."""
    try:
        import spacy
        from spacy.matcher import PhraseMatcher

        from app.config.settings import get_settings

        settings = get_settings()
        try:
            nlp = spacy.load(settings.SPACY_MODEL)
        except OSError:
            # Model not downloaded in this environment -> fall back to blank pipeline
            nlp = spacy.blank("en")

        matcher = PhraseMatcher(nlp.vocab, attr="LOWER")
        aliases = list(_alias_to_canonical().keys())
        patterns = [nlp.make_doc(alias) for alias in aliases]
        matcher.add("SKILLS", patterns)
        return nlp, matcher
    except ImportError:
        return None, None


def _regex_fallback_extract(text: str) -> List[str]:
    """Word-boundary regex matching used when spaCy isn't available."""
    text_lower = text.lower()
    found = set()
    for alias, canonical in _alias_to_canonical().items():
        if alias in SHORT_SKILLS:
            pattern = r"(?<![a-zA-Z0-9])" + re.escape(alias) + r"(?![a-zA-Z0-9])"
        else:
            pattern = r"\b" + re.escape(alias) + r"\b"
        if re.search(pattern, text_lower):
            found.add(canonical)
    return sorted(found)


def extract_skills(text: str) -> List[str]:
    """Extract a deduplicated, canonicalized list of skills from free text."""
    if not text:
        return []

    nlp, matcher = _get_spacy_matcher()
    if nlp is None or matcher is None:
        return _regex_fallback_extract(text)

    doc = nlp(text)
    matches = matcher(doc)
    alias_to_canonical = _alias_to_canonical()

    found = set()
    for _match_id, start, end in matches:
        span_text = doc[start:end].text.lower()
        # Guard against short-skill false positives even under spaCy,
        # e.g. "Go" matching inside "Google" if tokenization ever misfires.
        if span_text in SHORT_SKILLS and not doc[start].is_alpha:
            continue
        canonical = alias_to_canonical.get(span_text)
        if canonical:
            found.add(canonical)

    return sorted(found)


def get_all_known_skills() -> List[str]:
    return sorted(_load_skills_db().keys())
