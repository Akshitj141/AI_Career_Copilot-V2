"""Generates interview questions tailored to the candidate's resume."""

from app.models.resume_model import ResumeData
from app.models.interview_model import InterviewQuestions
from app.prompts.interview_prompt import INTERVIEW_PROMPT
from app.services.gemini_service import generate_structured_response


def get_interview_questions(resume: ResumeData, target_role: str) -> InterviewQuestions:
    project_summaries = "; ".join(p.raw_text[:150] for p in resume.projects) or "None listed"

    prompt = INTERVIEW_PROMPT.format(
        skills=", ".join(resume.skills) or "None detected",
        projects=project_summaries,
        target_role=target_role or "Software Engineer",
    )
    data = generate_structured_response(prompt)
    return InterviewQuestions(**data)
