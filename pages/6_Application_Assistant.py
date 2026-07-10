"""Application Assistant page: resume tips + cover letter generation."""

import streamlit as st

from app.services.application_service import get_application_assistance
from app.services.gemini_service import GeminiServiceError

st.set_page_config(page_title="Application Assistant", page_icon="✉️", layout="wide")
st.title("✉️ Application Assistant")

resume = st.session_state.get("resume_data")

if resume is None:
    st.warning("Please upload a resume on the Home page first.")
    st.stop()

jd_text = st.text_area("Job Description", height=200, placeholder="Paste the job description you're applying to...")

if st.button("✍️ Generate Application Assistance", type="primary"):
    if not jd_text.strip():
        st.error("Please paste a job description first.")
    else:
        with st.spinner("Drafting your cover letter and suggestions..."):
            try:
                result = get_application_assistance(resume, jd_text)
                st.session_state["application_result"] = result
            except GeminiServiceError as e:
                st.error(f"⚠️ {e}")
            except Exception as e:  # noqa: BLE001
                st.error(f"⚠️ Something went wrong: {e}")

result = st.session_state.get("application_result")
if result:
    st.divider()

    st.subheader("📝 Resume Improvement Suggestions")
    for s in result.resume_improvement_suggestions:
        st.write(f"- {s}")

    st.subheader("💌 Cover Letter")
    st.text_area("Generated Cover Letter", result.cover_letter, height=350)
    st.download_button("⬇️ Download Cover Letter (.txt)", result.cover_letter, file_name="cover_letter.txt")

    st.subheader("💡 Application Tips")
    for t in result.application_tips:
        st.write(f"- {t}")
