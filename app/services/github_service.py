"""Analyzes a public GitHub profile using the public GitHub REST API.

No authentication is required for public data, but an optional token
(GITHUB_TOKEN) can be set in .env to raise the rate limit from 60 to
5000 requests/hour.
"""

from collections import Counter
from typing import Optional

import requests

from app.config.settings import get_settings
from app.models.github_model import GithubProfile, RepoSummary

GITHUB_API_BASE = "https://api.github.com"


class GithubServiceError(Exception):
    pass


def _headers():
    settings = get_settings()
    headers = {"Accept": "application/vnd.github+json"}
    if settings.GITHUB_TOKEN:
        headers["Authorization"] = f"Bearer {settings.GITHUB_TOKEN}"
    return headers


def _suggest_portfolio_improvements(repo_count: int, languages: dict, top_repos: list) -> list:
    suggestions = []
    if repo_count == 0:
        suggestions.append("Your profile has no public repositories yet — push at least 2-3 solid projects.")
        return suggestions

    if repo_count < 3:
        suggestions.append("Add more public projects; aim for at least 3-5 well-documented repos.")

    no_description = [r for r in top_repos if not r.description]
    if no_description:
        suggestions.append("Add clear descriptions to your repositories so recruiters understand them at a glance.")

    if len(languages) == 1:
        suggestions.append("Diversify your tech stack across a couple more languages/frameworks.")

    low_star_repos = [r for r in top_repos if r.stars == 0]
    if len(low_star_repos) == len(top_repos) and top_repos:
        suggestions.append("Add a README with setup instructions, screenshots, or a live demo link to make projects more discoverable.")

    if not suggestions:
        suggestions.append("Great GitHub presence — keep it updated with your latest work.")

    return suggestions


def analyze_github_profile(username: str) -> GithubProfile:
    username = username.strip().lstrip("@")
    if not username:
        raise GithubServiceError("Please provide a GitHub username.")

    repos_resp = requests.get(
        f"{GITHUB_API_BASE}/users/{username}/repos",
        params={"per_page": 100, "sort": "updated"},
        headers=_headers(),
        timeout=10,
    )

    if repos_resp.status_code == 404:
        raise GithubServiceError(f"GitHub user '{username}' not found.")
    if repos_resp.status_code == 403:
        raise GithubServiceError("GitHub API rate limit exceeded. Try again later or add a GITHUB_TOKEN.")
    repos_resp.raise_for_status()

    repos = repos_resp.json()
    repos = [r for r in repos if not r.get("fork")]  # exclude forks for a cleaner picture

    language_counter = Counter(r["language"] for r in repos if r.get("language"))

    sorted_repos = sorted(repos, key=lambda r: r.get("stargazers_count", 0), reverse=True)
    top_repos = [
        RepoSummary(
            name=r["name"],
            description=r.get("description") or "",
            language=r.get("language") or "N/A",
            stars=r.get("stargazers_count", 0),
            forks=r.get("forks_count", 0),
            url=r.get("html_url", ""),
        )
        for r in sorted_repos[:5]
    ]

    tech_stack = [lang for lang, _count in language_counter.most_common()]

    suggestions = _suggest_portfolio_improvements(len(repos), dict(language_counter), top_repos)

    return GithubProfile(
        username=username,
        repo_count=len(repos),
        languages=dict(language_counter),
        top_repos=top_repos,
        tech_stack=tech_stack,
        portfolio_suggestions=suggestions,
    )
