"""AI Career Coach page."""

import streamlit as st

from app.services.career_service import get_career_advice
from app.services.gemini_service import GeminiServiceError

st.set_page_config(page_title="Career Coach", page_icon="🧑‍🏫", layout="wide")
st.title("🧑‍🏫 AI Career Coach")

resume = st.session_state.get("resume_data")

if resume is None:
    st.warning("Please upload a resume on the Home page first.")
    st.stop()

st.write("Get AI-generated feedback on your resume's strengths, weaknesses, and next steps.")

if st.button("✨ Get Career Advice", type="primary"):
    with st.spinner("Consulting your AI career coach..."):
        try:
            advice = get_career_advice(resume)
            st.session_state["career_advice"] = advice
        except GeminiServiceError as e:
            st.error(f"⚠️ {e}")
        except Exception as e:  # noqa: BLE001
            st.error(f"⚠️ Something went wrong: {e}")

advice = st.session_state.get("career_advice")
if advice:
    st.divider()
    col1, col2 = st.columns(2)
    with col1:
        with st.expander("✅ Strengths", expanded=True):
            for s in advice.strengths:
                st.write(f"- {s}")
    with col2:
        with st.expander("⚠️ Weaknesses", expanded=True):
            for w in advice.weaknesses:
                st.write(f"- {w}")

    with st.expander("🎯 Career Recommendations", expanded=True):
        for r in advice.recommendations:
            st.write(f"- {r}")

    with st.expander("📈 Improvement Suggestions", expanded=True):
        for i in advice.improvement_suggestions:
            st.write(f"- {i}")
