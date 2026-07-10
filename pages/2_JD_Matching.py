"""Job Description Matching page."""

import streamlit as st

from app.services.jd_service import match_resume_to_jd

st.set_page_config(page_title="JD Matching", page_icon="🧩", layout="wide")
st.title("🧩 Job Description Matching")

resume = st.session_state.get("resume_data")

if resume is None:
    st.warning("Please upload a resume on the Home page first.")
    st.stop()

st.write("Paste a job description below to see how well your resume matches it.")
jd_text = st.text_area("Job Description", height=250, placeholder="Paste the full job description here...")

if st.button("🔍 Match Resume to JD", type="primary"):
    if not jd_text.strip():
        st.error("Please paste a job description first.")
    else:
        with st.spinner("Analyzing skill overlap and semantic similarity..."):
            result = match_resume_to_jd(resume.raw_text, resume.skills, jd_text)
            st.session_state["jd_match_result"] = result

result = st.session_state.get("jd_match_result")
if result:
    st.divider()
    col1, col2, col3 = st.columns(3)
    col1.metric("Overall Match", f"{result.overall_match_percentage}%")
    col2.metric("Skill Match", f"{result.skill_match_percentage}%")
    col3.metric("Semantic Similarity", f"{result.semantic_similarity}%")

    st.progress(min(result.overall_match_percentage / 100, 1.0))

    col_a, col_b = st.columns(2)
    with col_a:
        st.markdown("**✅ Matched Skills**")
        if result.matched_skills:
            for s in result.matched_skills:
                st.write(f"- {s}")
        else:
            st.info("No overlapping skills found.")
    with col_b:
        st.markdown("**❌ Missing Skills (Skill Gap)**")
        if result.missing_skills:
            for s in result.missing_skills:
                st.write(f"- {s}")
        else:
            st.success("No skill gaps — great match!")

    st.caption(
        "Overall match blends skill-keyword overlap (60%) with embedding-based "
        "semantic similarity of full text (40%), so paraphrased experience still counts."
    )
