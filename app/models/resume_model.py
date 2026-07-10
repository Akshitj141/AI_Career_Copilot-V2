"""Domain models describing a parsed resume."""

from typing import List, Optional
from pydantic import BaseModel, Field


class ContactInfo(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    linkedin: Optional[str] = None
    github: Optional[str] = None
    location: Optional[str] = None


class Education(BaseModel):
    raw_text: str


class Experience(BaseModel):
    raw_text: str


class Project(BaseModel):
    raw_text: str


class Certification(BaseModel):
    raw_text: str


class ResumeData(BaseModel):
    """The single structured representation every downstream module consumes."""

    contact: ContactInfo = Field(default_factory=ContactInfo)
    sections: dict = Field(default_factory=dict)  # section_name -> raw text block

    education: List[Education] = Field(default_factory=list)
    experience: List[Experience] = Field(default_factory=list)
    projects: List[Project] = Field(default_factory=list)
    certifications: List[Certification] = Field(default_factory=list)
    achievements: List[str] = Field(default_factory=list)

    skills: List[str] = Field(default_factory=list)

    raw_text: str = ""
