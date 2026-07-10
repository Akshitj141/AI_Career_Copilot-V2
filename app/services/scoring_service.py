"""Rule-based ATS (Applicant Tracking System) scoring engine.

This is a transparent, weighted rubric rather than a black-box model —
deliberately so, since it needs to be explainable in an interview. Each
category has a max score; the overall score is the sum, out of 100.

Weights (out of 100):
    Contact Information   10
    Resume Structure       15
    Technical Skills       25
    Projects                15
    Experience              20
    Achievements             8
    Certifications           7
"""

from app.models.resume_model import ResumeData
from app.models.score_model import ATSScoreResult, CategoryScore
from app.services.resume_metrics_service import compute_metrics


def _score_contact(metrics: dict) -> CategoryScore:
    max_score = 10
    score = 0
    missing = []

    if metrics["has_email"]:
        score += 3
    else:
        missing.append("email")
    if metrics["has_phone"]:
        score += 3
    else:
        missing.append("phone number")
    if metrics["has_linkedin"]:
        score += 2
    else:
        missing.append("LinkedIn profile")
    if metrics["has_github"]:
        score += 2
    else:
        missing.append("GitHub profile")

    feedback = "Contact details look complete." if not missing else f"Missing: {', '.join(missing)}."
    return CategoryScore(name="Contact Information", score=score, max_score=max_score, feedback=feedback)


def _score_structure(resume: ResumeData, metrics: dict) -> CategoryScore:
    max_score = 15
    score = 0
    present_sections = [k for k, v in resume.sections.items() if v.strip()]

    expected = ["education", "experience", "projects", "skills"]
    found_expected = [s for s in expected if s in present_sections]
    score += len(found_expected) * 3  # up to 12

    if 200 <= metrics["word_count"] <= 1200:
        score += 3  # healthy length, not too sparse or bloated

    feedback = f"{len(found_expected)}/{len(expected)} core sections detected."
    return CategoryScore(name="Resume Structure", score=min(score, max_score), max_score=max_score, feedback=feedback)


def _score_skills(metrics: dict) -> CategoryScore:
    max_score = 25
    n = metrics["num_skills"]
    score = min(n * 2.5, max_score)  # 10+ solid skills maxes this out
    feedback = f"{n} distinct skills detected."
    return CategoryScore(name="Technical Skills", score=round(score, 1), max_score=max_score, feedback=feedback)


def _score_projects(metrics: dict) -> CategoryScore:
    max_score = 15
    n = metrics["num_projects"]
    score = min(n * 5, max_score)  # 3+ projects maxes this out
    feedback = f"{n} project(s) listed."
    return CategoryScore(name="Projects", score=score, max_score=max_score, feedback=feedback)


def _score_experience(metrics: dict) -> CategoryScore:
    max_score = 20
    n = metrics["num_experiences"]
    score = min(n * 7, max_score)
    feedback = f"{n} experience/internship entr{'y' if n == 1 else 'ies'} found."
    return CategoryScore(name="Experience", score=score, max_score=max_score, feedback=feedback)


def _score_achievements(metrics: dict) -> CategoryScore:
    max_score = 8
    n = metrics["num_achievements"]
    score = min(n * 2, max_score)
    feedback = f"{n} achievement(s)/award(s) listed."
    return CategoryScore(name="Achievements", score=score, max_score=max_score, feedback=feedback)


def _score_certifications(metrics: dict) -> CategoryScore:
    max_score = 7
    n = metrics["num_certifications"]
    score = min(n * 3.5, max_score)
    feedback = f"{n} certification(s) listed."
    return CategoryScore(name="Certifications", score=round(score, 1), max_score=max_score, feedback=feedback)


def calculate_ats_score(resume: ResumeData) -> ATSScoreResult:
    metrics = compute_metrics(resume)

    categories = [
        _score_contact(metrics),
        _score_structure(resume, metrics),
        _score_skills(metrics),
        _score_projects(metrics),
        _score_experience(metrics),
        _score_achievements(metrics),
        _score_certifications(metrics),
    ]

    overall = round(sum(c.score for c in categories), 1)

    strengths = [c.name for c in categories if c.percentage >= 75]
    weaknesses = [c.name for c in categories if c.percentage < 50]

    recommendations = []
    if not metrics["has_linkedin"]:
        recommendations.append("Add your LinkedIn profile URL near the top of your resume.")
    if not metrics["has_github"]:
        recommendations.append("Add your GitHub profile to showcase your code.")
    if metrics["num_projects"] < 3:
        recommendations.append("Add more projects (aim for at least 3) with measurable outcomes.")
    if metrics["num_skills"] < 8:
        recommendations.append("List more relevant technical skills matching your target roles.")
    if metrics["num_certifications"] == 0:
        recommendations.append("Consider adding relevant certifications to strengthen credibility.")
    if metrics["word_count"] < 200:
        recommendations.append("Your resume looks sparse — add more detail to each section.")
    if metrics["word_count"] > 1200:
        recommendations.append("Your resume is lengthy — consider trimming to 1 page for freshers.")

    return ATSScoreResult(
        overall_score=overall,
        category_scores=categories,
        strengths=strengths,
        weaknesses=weaknesses,
        recommendations=recommendations,
    )
