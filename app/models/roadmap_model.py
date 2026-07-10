"""Domain model for the 30/60/90-day learning roadmap."""

from typing import List
from pydantic import BaseModel, Field


class RoadmapPhase(BaseModel):
    duration: str  # "30 Days", "60 Days", "90 Days"
    topics: List[str] = Field(default_factory=list)
    resources: List[str] = Field(default_factory=list)
    suggested_projects: List[str] = Field(default_factory=list)


class LearningRoadmap(BaseModel):
    plan_30: RoadmapPhase
    plan_60: RoadmapPhase
    plan_90: RoadmapPhase
