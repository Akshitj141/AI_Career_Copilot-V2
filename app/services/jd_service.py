"""Orchestrates resume <-> job description matching.

Combines two signals:
1. Skill matching (set overlap between resume skills and JD skills)
2. Semantic similarity (embedding-based similarity of full texts)

The overall match percentage is a weighted blend of both, since a
resume can be semantically relevant even if it doesn't use the exact
same skill keywords as the JD (and vice versa).
"""

from app.models.job_match_model import JobMatchResult
from app.services.skill_service import extract_skills
from app.services.semantic_matching_service import compute_semantic_similarity

# Weighted blend: keyword/skill overlap matters most for ATS-style
# screening, semantic similarity captures the "spirit" of the match.
SKILL_WEIGHT = 0.6
SEMANTIC_WEIGHT = 0.4


def match_resume_to_jd(resume_text: str, resume_skills: list, jd_text: str) -> JobMatchResult:
    jd_skills = extract_skills(jd_text)

    resume_skills_set = {s.lower() for s in resume_skills}
    jd_skills_set = {s.lower() for s in jd_skills}

    matched = sorted(resume_skills_set & jd_skills_set)
    missing = sorted(jd_skills_set - resume_skills_set)

    skill_match_pct = (
        round((len(matched) / len(jd_skills_set)) * 100, 1) if jd_skills_set else 0.0
    )

    semantic_similarity = compute_semantic_similarity(resume_text, jd_text)

    overall = round(
        (skill_match_pct * SKILL_WEIGHT) + (semantic_similarity * SEMANTIC_WEIGHT), 1
    )

    return JobMatchResult(
        matched_skills=[s.title() if s.islower() else s for s in matched],
        missing_skills=[s.title() if s.islower() else s for s in missing],
        jd_skills=jd_skills,
        skill_match_percentage=skill_match_pct,
        semantic_similarity=semantic_similarity,
        overall_match_percentage=overall,
    )
