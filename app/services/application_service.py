"""Generates resume-improvement suggestions, a cover letter, and application tips."""

from app.models.resume_model import ResumeData
from app.models.application_model import ApplicationAssistance
from app.prompts.application_prompt import APPLICATION_ASSISTANT_PROMPT
from app.services.gemini_service import generate_structured_response
from app.utils.helpers import truncate_text


def get_application_assistance(resume: ResumeData, jd_text: str) -> ApplicationAssistance:
    prompt = APPLICATION_ASSISTANT_PROMPT.format(
        resume_text=truncate_text(resume.raw_text),
        jd_text=truncate_text(jd_text, 3000),
        candidate_name=resume.contact.name or "Candidate",
    )
    data = generate_structured_response(prompt)
    return ApplicationAssistance(**data)
