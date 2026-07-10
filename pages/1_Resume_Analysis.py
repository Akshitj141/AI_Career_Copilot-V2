"""Resume Analysis page: structured breakdown + ATS score."""

import streamlit as st

from app.services.scoring_service import calculate_ats_score
from app.services.resume_metrics_service import compute_metrics

st.set_page_config(page_title="Resume Analysis", page_icon="📄", layout="wide")
st.title("📄 Resume Analysis")

resume = st.session_state.get("resume_data")

if resume is None:
    st.warning("Please upload a resume on the Home page first.")
    st.stop()

metrics = compute_metrics(resume)

# --- Structured resume info ---
st.subheader("Structured Resume Information")

col1, col2 = st.columns(2)
with col1:
    st.markdown("**Contact Information**")
    st.json(resume.contact.model_dump())

    st.markdown("**Skills**")
    st.write(", ".join(resume.skills) if resume.skills else "None detected")

with col2:
    st.markdown("**Quick Metrics**")
    st.json(metrics)

st.divider()

tabs = st.tabs(["🎓 Education", "💼 Experience", "🚀 Projects", "📜 Certifications", "🏆 Achievements"])

with tabs[0]:
    if resume.education:
        for e in resume.education:
            st.markdown(f"- {e.raw_text}")
    else:
        st.info("No education entries detected.")

with tabs[1]:
    if resume.experience:
        for e in resume.experience:
            st.markdown(f"- {e.raw_text}")
    else:
        st.info("No experience entries detected.")

with tabs[2]:
    if resume.projects:
        for p in resume.projects:
            st.markdown(f"- {p.raw_text}")
    else:
        st.info("No project entries detected.")

with tabs[3]:
    if resume.certifications:
        for c in resume.certifications:
            st.markdown(f"- {c.raw_text}")
    else:
        st.info("No certifications detected.")

with tabs[4]:
    if resume.achievements:
        for a in resume.achievements:
            st.markdown(f"- {a}")
    else:
        st.info("No achievements detected.")

st.divider()

# --- ATS Score ---
st.subheader("🎯 ATS Score")

if st.button("Generate ATS Score", type="primary"):
    with st.spinner("Scoring your resume..."):
        result = calculate_ats_score(resume)
        st.session_state["ats_result"] = result

ats_result = st.session_state.get("ats_result")
if ats_result:
    st.metric("Overall ATS Score", f"{ats_result.overall_score}/100")
    st.progress(min(ats_result.overall_score / 100, 1.0))

    st.markdown("**Score Breakdown**")
    for cat in ats_result.category_scores:
        st.write(f"{cat.name}: {cat.score}/{cat.max_score} ({cat.percentage}%) — {cat.feedback}")
        st.progress(cat.percentage / 100)

    col_a, col_b = st.columns(2)
    with col_a:
        st.markdown("**✅ Strengths**")
        for s in ats_result.strengths or ["None identified"]:
            st.write(f"- {s}")
    with col_b:
        st.markdown("**⚠️ Weaknesses**")
        for w in ats_result.weaknesses or ["None identified"]:
            st.write(f"- {w}")

    st.markdown("**💡 Recommendations**")
    for r in ats_result.recommendations or ["Looking good — no major changes needed."]:
        st.write(f"- {r}")

    report_text = (
        f"ATS SCORE REPORT\n"
        f"Overall Score: {ats_result.overall_score}/100\n\n"
        + "\n".join(f"{c.name}: {c.score}/{c.max_score} ({c.percentage}%) - {c.feedback}" for c in ats_result.category_scores)
        + "\n\nStrengths:\n" + "\n".join(f"- {s}" for s in ats_result.strengths)
        + "\n\nWeaknesses:\n" + "\n".join(f"- {w}" for w in ats_result.weaknesses)
        + "\n\nRecommendations:\n" + "\n".join(f"- {r}" for r in ats_result.recommendations)
    )
    st.download_button("⬇️ Download ATS Report (.txt)", report_text, file_name="ats_report.txt")
