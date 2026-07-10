"""Learning Roadmap page: 30/60/90-day plan."""

import streamlit as st

from app.services.roadmap_service import get_learning_roadmap
from app.services.gemini_service import GeminiServiceError

st.set_page_config(page_title="Learning Roadmap", page_icon="🗺️", layout="wide")
st.title("🗺️ Learning Roadmap")

resume = st.session_state.get("resume_data")

if resume is None:
    st.warning("Please upload a resume on the Home page first.")
    st.stop()

target_role = st.text_input("Target Role", placeholder="e.g. Backend Developer, Data Scientist, ML Engineer")

if st.button("🚀 Generate Roadmap", type="primary"):
    with st.spinner("Building your personalized roadmap..."):
        try:
            roadmap = get_learning_roadmap(resume.skills, target_role)
            st.session_state["roadmap"] = roadmap
        except GeminiServiceError as e:
            st.error(f"⚠️ {e}")
        except Exception as e:  # noqa: BLE001
            st.error(f"⚠️ Something went wrong: {e}")

roadmap = st.session_state.get("roadmap")
if roadmap:
    st.divider()
    tabs = st.tabs(["📅 30 Days", "📅 60 Days", "📅 90 Days"])
    phases = [roadmap.plan_30, roadmap.plan_60, roadmap.plan_90]

    for tab, phase in zip(tabs, phases):
        with tab:
            st.subheader(phase.duration)
            st.markdown("**Topics to Learn**")
            for t in phase.topics:
                st.write(f"- {t}")
            st.markdown("**Recommended Resources**")
            for r in phase.resources:
                st.write(f"- {r}")
            st.markdown("**Suggested Projects**")
            for p in phase.suggested_projects:
                st.write(f"- {p}")
