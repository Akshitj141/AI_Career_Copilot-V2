"""Thin wrapper around the Google Gemini API.

Centralizing the API call here means every other service just hands
over a prompt and gets back parsed JSON — they don't need to know
anything about the Gemini SDK itself. This is the standard "adapter"
pattern and is worth mentioning in an interview.

Uses the current `google-genai` SDK (the older `google-generativeai`
package is deprecated).
"""

from functools import lru_cache
from typing import Optional

from app.config.settings import get_settings
from app.utils.helpers import safe_json_parse


class GeminiServiceError(Exception):
    pass


@lru_cache
def _get_client():
    from google import genai

    settings = get_settings()
    if not settings.GEMINI_API_KEY:
        raise GeminiServiceError(
            "GEMINI_API_KEY is not set. Add it to your .env file to enable AI features."
        )
    return genai.Client(api_key=settings.GEMINI_API_KEY)


def generate_structured_response(prompt: str) -> Optional[dict]:
    """Sends `prompt` to Gemini and returns a parsed JSON dict.

    The prompt is expected to explicitly instruct the model to reply
    with ONLY JSON (see app/prompts/*.py for examples).
    """
    settings = get_settings()
    client = _get_client()
    response = client.models.generate_content(model=settings.GEMINI_MODEL, contents=prompt)
    raw_text = response.text if hasattr(response, "text") else str(response)
    parsed = safe_json_parse(raw_text)
    if parsed is None:
        raise GeminiServiceError("Gemini did not return valid JSON. Raw response logged for debugging.")
    return parsed


def generate_text_response(prompt: str) -> str:
    """Sends `prompt` to Gemini and returns raw text (for free-form content like cover letters)."""
    settings = get_settings()
    client = _get_client()
    response = client.models.generate_content(model=settings.GEMINI_MODEL, contents=prompt)
    return response.text if hasattr(response, "text") else str(response)
