"""Generates AI career coaching advice from a parsed resume."""

from app.models.resume_model import ResumeData
from app.models.career_model import CareerAdvice
from app.prompts.career_prompt import CAREER_COACH_PROMPT
from app.services.gemini_service import generate_structured_response
from app.utils.helpers import truncate_text


def get_career_advice(resume: ResumeData) -> CareerAdvice:
    prompt = CAREER_COACH_PROMPT.format(
        resume_text=truncate_text(resume.raw_text),
        skills=", ".join(resume.skills) or "None detected",
    )
    data = generate_structured_response(prompt)
    return CareerAdvice(**data)
