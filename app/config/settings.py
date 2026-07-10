"""
Application settings.

Centralizes all configuration in one place so the rest of the codebase
never reads os.environ directly. Values are loaded from environment
variables / a local .env file using pydantic-settings.
"""

from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # --- Gemini / LLM configuration ---
    GEMINI_API_KEY: str = ""
    GEMINI_MODEL: str = "gemini-1.5-flash"

    # --- Optional GitHub token (raises API rate limits, not required) ---
    GITHUB_TOKEN: str = ""

    # --- NLP model configuration ---
    SENTENCE_TRANSFORMER_MODEL: str = "all-MiniLM-L6-v2"
    SPACY_MODEL: str = "en_core_web_sm"

    # --- App behaviour ---
    MAX_RESUME_PAGES: int = 10
    APP_NAME: str = "AI Career Copilot"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


@lru_cache
def get_settings() -> Settings:
    """Cached settings instance so we don't re-read env vars everywhere."""
    return Settings()
