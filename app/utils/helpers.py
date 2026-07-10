"""Small generic helpers shared across services."""

import json
import re
from typing import Any, Optional


def safe_json_parse(raw_text: str) -> Optional[Any]:
    """Best-effort JSON parsing of an LLM response.

    Gemini is instructed to return pure JSON, but models sometimes wrap
    output in markdown code fences. This strips those before parsing so
    callers get a plain dict/list back, or None if parsing still fails.
    """
    if not raw_text:
        return None

    cleaned = raw_text.strip()
    cleaned = re.sub(r"^```(json)?", "", cleaned.strip(), flags=re.I).strip()
    cleaned = re.sub(r"```$", "", cleaned.strip()).strip()

    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        # Last resort: grab the outermost {...} or [...] block
        match = re.search(r"(\{.*\}|\[.*\])", cleaned, re.DOTALL)
        if match:
            try:
                return json.loads(match.group(1))
            except json.JSONDecodeError:
                return None
        return None


def truncate_text(text: str, max_chars: int = 6000) -> str:
    """Keep prompts within a reasonable size for the LLM."""
    if len(text) <= max_chars:
        return text
    return text[:max_chars] + "\n...[truncated]"


def dedupe_preserve_order(items):
    seen = set()
    result = []
    for item in items:
        key = item.lower() if isinstance(item, str) else item
        if key not in seen:
            seen.add(key)
            result.append(item)
    return result
