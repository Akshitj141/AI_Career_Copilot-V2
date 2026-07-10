"""Domain model for AI career coaching output."""

from typing import List
from pydantic import BaseModel, Field


class CareerAdvice(BaseModel):
    strengths: List[str] = Field(default_factory=list)
    weaknesses: List[str] = Field(default_factory=list)
    recommendations: List[str] = Field(default_factory=list)
    improvement_suggestions: List[str] = Field(default_factory=list)
