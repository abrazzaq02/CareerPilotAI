from __future__ import annotations

from typing import Any
import requests

from ..config import get_settings

settings = get_settings()

DEMO_JOBS = [
    {
        "title": "AI Engineer Intern",
        "company": "NovaMind Labs",
        "location": "Remote",
        "salary": "$25/hr",
        "url": "https://example.com/jobs/ai-engineer-intern",
        "description": "Build AI agents using Python, FastAPI, LangChain, OpenAI APIs, Docker, Git, REST APIs, and PostgreSQL. Internship role for students with machine learning projects.",
        "source": "demo",
    },
    {
        "title": "Machine Learning Intern",
        "company": "VisionScale AI",
        "location": "Remote",
        "salary": "Not listed",
        "url": "https://example.com/jobs/ml-intern",
        "description": "Work on computer vision models using Python, PyTorch, OpenCV, data preprocessing, evaluation metrics, GitHub, and model deployment.",
        "source": "demo",
    },
    {
        "title": "Backend AI Intern",
        "company": "CloudHire Systems",
        "location": "Hybrid",
        "salary": "$20/hr",
        "url": "https://example.com/jobs/backend-ai-intern",
        "description": "Develop REST APIs with FastAPI, PostgreSQL, Docker, AWS, CI/CD, authentication, and integrations with LLM APIs.",
        "source": "demo",
    },
    {
        "title": "Data Science Intern",
        "company": "InsightWorks",
        "location": "Remote",
        "salary": "$18/hr",
        "url": "https://example.com/jobs/data-science-intern",
        "description": "Analyze datasets using Python, Pandas, NumPy, SQL, scikit-learn, dashboards, feature engineering, and model evaluation.",
        "source": "demo",
    },
]


def search_jobs(role: str, location: str, experience: str = "Internship", limit: int = 10) -> list[dict[str, Any]]:
    # JSearch-ready integration. Falls back to polished demo data when no key exists.
    if settings.jsearch_api_key:
        try:
            query = f"{role} {experience} {location}"
            response = requests.get(
                "https://jsearch.p.rapidapi.com/search",
                headers={
                    "X-RapidAPI-Key": settings.jsearch_api_key,
                    "X-RapidAPI-Host": "jsearch.p.rapidapi.com",
                },
                params={"query": query, "page": "1", "num_pages": "1"},
                timeout=15,
            )
            response.raise_for_status()
            data = response.json().get("data", [])
            jobs = []
            for item in data[:limit]:
                jobs.append({
                    "title": item.get("job_title", role),
                    "company": item.get("employer_name", "Unknown"),
                    "location": item.get("job_city") or item.get("job_country") or location,
                    "salary": item.get("job_salary") or "Not listed",
                    "url": item.get("job_apply_link") or "",
                    "description": item.get("job_description") or "",
                    "source": "jsearch",
                })
            if jobs:
                return jobs
        except Exception:
            pass

    filtered = [job for job in DEMO_JOBS if role.lower().split()[0] in job["title"].lower() or "intern" in job["title"].lower()]
    return (filtered or DEMO_JOBS)[:limit]
