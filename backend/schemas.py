from pydantic import BaseModel, EmailStr, Field
from typing import Any


class UserCreate(BaseModel):
    name: str
    email: EmailStr
    skills: list[str] = []
    preferred_roles: list[str] = []
    preferred_locations: list[str] = ["Remote"]


class UserOut(BaseModel):
    id: int
    name: str
    email: EmailStr
    skills: list[str]
    preferred_roles: list[str]
    preferred_locations: list[str]


class ResumeAnalysisOut(BaseModel):
    resume_id: int
    resume_score: float
    extracted: dict[str, Any]
    recommendations: list[str]


class GitHubRequest(BaseModel):
    github_url: str


class JobSearchRequest(BaseModel):
    role: str = "AI Engineer Intern"
    location: str = "Remote"
    experience: str = "Internship"
    limit: int = Field(default=10, ge=1, le=25)


class JobOut(BaseModel):
    id: int | None = None
    title: str
    company: str
    location: str
    salary: str = "Not listed"
    url: str = ""
    description: str
    match_score: float = 0.0
    source: str = "demo"


class MatchRequest(BaseModel):
    resume_text: str
    job_description: str


class MatchOut(BaseModel):
    match_score: float
    found_skills: list[str]
    missing_skills: list[str]
    ats_keywords: list[str]
    recommendations: list[str]


class OptimizeRequest(BaseModel):
    resume_bullets: list[str]
    job_description: str


class CoverLetterRequest(BaseModel):
    candidate_name: str
    role: str
    company: str
    resume_summary: str
    job_description: str


class InterviewRequest(BaseModel):
    role: str
    skills: list[str]
    difficulty: str = "Internship"


class InterviewEvaluationRequest(BaseModel):
    question: str
    answer: str
    role: str


class ApplicationCreate(BaseModel):
    user_id: int
    job: JobOut
    status: str = "Saved"
    notes: str = ""


class ApplicationStatusUpdate(BaseModel):
    status: str
    notes: str = ""
