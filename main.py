"""
AI Career Copilot — Home Page

This is the Streamlit entry point. It handles the resume upload once,
parses it, and stores the structured ResumeData in st.session_state so
every other page (in /pages) can reuse it without re-uploading or
re-parsing. Nothing is written to disk — everything lives in memory for
the duration of the session only (see Privacy section in the README).
"""

import streamlit as st

from app.config.settings import get_settings
from app.services.pdf_service import extract_text_from_pdf, PDFExtractionError
from app.services.parser_service import parse_resume
from app.services.resume_metrics_service import compute_metrics

st.set_page_config(
    page_title="AI Career Copilot",
    page_icon="🎯",
    layout="wide",
)

settings = get_settings()


def init_session_state():
    st.session_state.setdefault("resume_data", None)
    st.session_state.setdefault("resume_filename", None)


def render_header():
    st.title("🎯 AI Career Copilot")
    st.caption(
        "Upload your resume once — analyze it, match it against job "
        "descriptions, and get AI-powered career guidance across every page."
    )


def render_upload_section():
    st.subheader("📄 Upload Your Resume")
    uploaded_file = st.file_uploader("Upload a PDF resume", type=["pdf"])

    if uploaded_file is not None:
        with st.spinner("Extracting and parsing your resume..."):
            try:
                raw_text = extract_text_from_pdf(uploaded_file)
                resume_data = parse_resume(raw_text)
                st.session_state["resume_data"] = resume_data
                st.session_state["resume_filename"] = uploaded_file.name
                st.success(f"✅ Parsed **{uploaded_file.name}** successfully.")
            except PDFExtractionError as e:
                st.error(f"❌ {e}")
            except Exception as e:  # noqa: BLE001
                st.error(f"❌ Something went wrong while parsing: {e}")


def render_summary():
    resume = st.session_state.get("resume_data")
    if resume is None:
        st.info("👆 Upload a resume to get started, then use the sidebar to explore each module.")
        return

    st.divider()
    st.subheader("Quick Summary")

    metrics = compute_metrics(resume)
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Skills Detected", metrics["num_skills"])
    col2.metric("Projects", metrics["num_projects"])
    col3.metric("Experience Entries", metrics["num_experiences"])
    col4.metric("Certifications", metrics["num_certifications"])

    with st.expander("👤 Detected Contact Info"):
        st.write(resume.contact.model_dump())

    with st.expander("🛠️ Detected Skills"):
        st.write(", ".join(resume.skills) if resume.skills else "No skills detected.")

    st.divider()
    st.subheader("🧭 Explore the modules")
    st.markdown(
        """
        Use the **sidebar** to navigate:
        - **1. Resume Analysis** — full structured breakdown + ATS score
        - **2. JD Matching** — compare your resume against a job description
        - **3. Career Coach** — AI strengths / weaknesses / recommendations
        - **4. Learning Roadmap** — a 30/60/90-day upskilling plan
        - **5. Interview Preparation** — tailored interview questions
        - **6. Application Assistant** — cover letter + resume tips
        - **7. GitHub Analyzer** — analyze your public GitHub profile
        """
    )


def render_sidebar():
    with st.sidebar:
        st.header(settings.APP_NAME)
        if st.session_state.get("resume_filename"):
            st.success(f"Loaded: {st.session_state['resume_filename']}")
            if st.button("🗑️ Clear resume"):
                st.session_state["resume_data"] = None
                st.session_state["resume_filename"] = None
                st.rerun()
        else:
            st.warning("No resume uploaded yet.")
        st.divider()
        st.caption("Built with Streamlit + Gemini · No data is stored permanently.")


def main():
    init_session_state()
    render_sidebar()
    render_header()
    render_upload_section()
    render_summary()


if __name__ == "__main__":
    main()
