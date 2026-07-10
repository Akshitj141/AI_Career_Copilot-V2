"""GitHub Analyzer page."""

import streamlit as st

from app.services.github_service import analyze_github_profile, GithubServiceError

st.set_page_config(page_title="GitHub Analyzer", page_icon="🐙", layout="wide")
st.title("🐙 GitHub Profile Analyzer")

st.write("Analyze any public GitHub profile to see repo stats and portfolio suggestions.")

default_username = ""
resume = st.session_state.get("resume_data")
if resume and resume.contact.github:
    # Pre-fill from the resume's detected GitHub link if available
    default_username = resume.contact.github.rstrip("/").split("/")[-1]

username = st.text_input("GitHub Username", value=default_username, placeholder="e.g. torvalds")

if st.button("🔎 Analyze Profile", type="primary"):
    if not username.strip():
        st.error("Please enter a GitHub username.")
    else:
        with st.spinner("Fetching GitHub data..."):
            try:
                profile = analyze_github_profile(username)
                st.session_state["github_profile"] = profile
            except GithubServiceError as e:
                st.error(f"⚠️ {e}")
            except Exception as e:  # noqa: BLE001
                st.error(f"⚠️ Something went wrong: {e}")

profile = st.session_state.get("github_profile")
if profile:
    st.divider()
    col1, col2 = st.columns(2)
    col1.metric("Public Repositories", profile.repo_count)
    col2.metric("Languages Used", len(profile.languages))

    st.markdown("**🛠️ Tech Stack**")
    st.write(", ".join(profile.tech_stack) if profile.tech_stack else "No languages detected.")

    st.markdown("**⭐ Top Repositories**")
    if profile.top_repos:
        for repo in profile.top_repos:
            st.markdown(
                f"**[{repo.name}]({repo.url})** · {repo.language} · ⭐ {repo.stars} · 🍴 {repo.forks}"
                f"\n\n{repo.description or '_No description provided._'}"
            )
            st.divider()
    else:
        st.info("No public repositories found.")

    st.markdown("**💡 Portfolio Suggestions**")
    for s in profile.portfolio_suggestions:
        st.write(f"- {s}")
