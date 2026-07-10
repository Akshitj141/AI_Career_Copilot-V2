"""Interview Preparation page."""

import streamlit as st

from app.services.interview_service import get_interview_questions
from app.services.gemini_service import GeminiServiceError

st.set_page_config(page_title="Interview Preparation", page_icon="🎤", layout="wide")
st.title("🎤 Interview Preparation")

resume = st.session_state.get("resume_data")

if resume is None:
    st.warning("Please upload a resume on the Home page first.")
    st.stop()

target_role = st.text_input("Target Role (optional)", placeholder="e.g. Frontend Developer")

if st.button("🎯 Generate Interview Questions", type="primary"):
    with st.spinner("Preparing tailored interview questions..."):
        try:
            questions = get_interview_questions(resume, target_role)
            st.session_state["interview_questions"] = questions
        except GeminiServiceError as e:
            st.error(f"⚠️ {e}")
        except Exception as e:  # noqa: BLE001
            st.error(f"⚠️ Something went wrong: {e}")

questions = st.session_state.get("interview_questions")
if questions:
    st.divider()
    tabs = st.tabs(["💻 Technical", "🗣️ Behavioral", "🚀 Project-Based", "🔍 Follow-up"])

    with tabs[0]:
        for q in questions.technical:
            st.write(f"- {q}")
    with tabs[1]:
        for q in questions.behavioral:
            st.write(f"- {q}")
    with tabs[2]:
        for q in questions.project_based:
            st.write(f"- {q}")
    with tabs[3]:
        for q in questions.follow_up:
            st.write(f"- {q}")
