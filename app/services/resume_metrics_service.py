"""Derives simple quantitative metrics from a parsed ResumeData object.

These metrics feed directly into the ATS scoring engine, and are also
shown to the user as quick-glance stats on the Resume Analysis page.
"""

from app.models.resume_model import ResumeData


def compute_metrics(resume: ResumeData) -> dict:
    return {
        "num_skills": len(resume.skills),
        "num_projects": len(resume.projects),
        "num_experiences": len(resume.experience),
        "num_certifications": len(resume.certifications),
        "num_achievements": len(resume.achievements),
        "num_education_entries": len(resume.education),
        "has_email": bool(resume.contact.email),
        "has_phone": bool(resume.contact.phone),
        "has_linkedin": bool(resume.contact.linkedin),
        "has_github": bool(resume.contact.github),
        "word_count": len(resume.raw_text.split()),
    }
