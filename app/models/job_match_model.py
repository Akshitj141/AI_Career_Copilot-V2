"""Domain models for resume <-> job description matching."""

from typing import List
from pydantic import BaseModel, Field


class JobMatchResult(BaseModel):
    matched_skills: List[str] = Field(default_factory=list)
    missing_skills: List[str] = Field(default_factory=list)
    jd_skills: List[str] = Field(default_factory=list)

    skill_match_percentage: float = 0.0
    semantic_similarity: float = 0.0
    overall_match_percentage: float = 0.0
