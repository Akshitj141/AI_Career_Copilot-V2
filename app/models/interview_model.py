"""Domain model for generated interview questions."""

from typing import List
from pydantic import BaseModel, Field


class InterviewQuestions(BaseModel):
    technical: List[str] = Field(default_factory=list)
    behavioral: List[str] = Field(default_factory=list)
    project_based: List[str] = Field(default_factory=list)
    follow_up: List[str] = Field(default_factory=list)
