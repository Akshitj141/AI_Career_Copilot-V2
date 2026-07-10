"""Domain models for the ATS scoring engine."""

from typing import List
from pydantic import BaseModel, Field


class CategoryScore(BaseModel):
    name: str
    score: float
    max_score: float
    feedback: str = ""

    @property
    def percentage(self) -> float:
        if self.max_score == 0:
            return 0.0
        return round((self.score / self.max_score) * 100, 1)


class ATSScoreResult(BaseModel):
    overall_score: float
    category_scores: List[CategoryScore] = Field(default_factory=list)
    strengths: List[str] = Field(default_factory=list)
    weaknesses: List[str] = Field(default_factory=list)
    recommendations: List[str] = Field(default_factory=list)
