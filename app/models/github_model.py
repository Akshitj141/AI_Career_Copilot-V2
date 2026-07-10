"""Domain model for the GitHub profile analyzer."""

from typing import Dict, List
from pydantic import BaseModel, Field


class RepoSummary(BaseModel):
    name: str
    description: str = ""
    language: str = ""
    stars: int = 0
    forks: int = 0
    url: str = ""


class GithubProfile(BaseModel):
    username: str
    repo_count: int = 0
    languages: Dict[str, int] = Field(default_factory=dict)  # language -> repo count
    top_repos: List[RepoSummary] = Field(default_factory=list)
    tech_stack: List[str] = Field(default_factory=list)
    portfolio_suggestions: List[str] = Field(default_factory=list)
