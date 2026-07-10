"""Central place for every regex pattern used in resume parsing.

Keeping them here (instead of scattered inline) makes the parser easier
to read and easier to tune during a demo / interview walkthrough.
"""

import re

EMAIL_REGEX = re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}")

PHONE_REGEX = re.compile(
    r"(\+?\d{1,3}[-.\s]?)?(\(?\d{3,4}\)?[-.\s]?)?\d{3}[-.\s]?\d{3,4}[-.\s]?\d{0,4}"
)

LINKEDIN_REGEX = re.compile(r"(https?://)?(www\.)?linkedin\.com/in/[A-Za-z0-9\-_/]+", re.I)

GITHUB_REGEX = re.compile(r"(https?://)?(www\.)?github\.com/[A-Za-z0-9\-_/]+", re.I)

# A "name" heuristic: first non-empty line of the resume that isn't an
# email/phone/link and is short enough to plausibly be a person's name.
NAME_LINE_MAX_WORDS = 5
