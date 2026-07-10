"""Basic text-cleaning helpers applied right after PDF extraction."""

import re


def clean_text(text: str) -> str:
    """Normalize whitespace and strip characters that break downstream parsing."""
    if not text:
        return ""

    # Normalize different newline styles
    text = text.replace("\r\n", "\n").replace("\r", "\n")

    # Collapse repeated blank lines
    text = re.sub(r"\n{3,}", "\n\n", text)

    # Collapse runs of spaces/tabs (but keep newlines)
    text = re.sub(r"[ \t]{2,}", " ", text)

    # Remove stray non-printable / control characters
    text = re.sub(r"[^\x09\x0A\x20-\x7E]", "", text)

    return text.strip()


def split_lines(text: str):
    """Return non-empty, stripped lines."""
    return [line.strip() for line in text.split("\n") if line.strip()]
