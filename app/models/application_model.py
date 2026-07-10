"""Domain model for the application assistant (cover letter, tips)."""

from typing import List
from pydantic import BaseModel, Field


class ApplicationAssistance(BaseModel):
    resume_improvement_suggestions: List[str] = Field(default_factory=list)
    cover_letter: str = ""
    application_tips: List[str] = Field(default_factory=list)
