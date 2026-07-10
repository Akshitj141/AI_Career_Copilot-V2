"""Generates a 30/60/90-day learning roadmap."""

from app.models.roadmap_model import LearningRoadmap
from app.prompts.roadmap_prompt import ROADMAP_PROMPT
from app.services.gemini_service import generate_structured_response


def get_learning_roadmap(skills: list, target_role: str) -> LearningRoadmap:
    prompt = ROADMAP_PROMPT.format(
        skills=", ".join(skills) or "None detected",
        target_role=target_role or "Software Engineer",
    )
    data = generate_structured_response(prompt)
    return LearningRoadmap(**data)
