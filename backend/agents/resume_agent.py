from __future__ import annotations

import io
import json
import re
from typing import Any

import pdfplumber
from docx import Document

from ..services.llm_client import llm

SKILL_LIBRARY = [
    "python", "fastapi", "django", "flask", "streamlit", "sql", "postgresql", "mysql",
    "mongodb", "machine learning", "deep learning", "tensorflow", "pytorch", "scikit-learn",
    "pandas", "numpy", "opencv", "computer vision", "nlp", "langchain", "langgraph",
    "openai", "rag", "docker", "aws", "azure", "gcp", "git", "github", "ci/cd",
    "rest api", "javascript", "typescript", "react", "next.js", "html", "css", "linux",
]


def extract_text_from_upload(filename: str, content: bytes) -> str:
    lower = filename.lower()
    if lower.endswith(".pdf"):
        with pdfplumber.open(io.BytesIO(content)) as pdf:
            return "\n".join(page.extract_text() or "" for page in pdf.pages)
    if lower.endswith(".docx"):
        document = Document(io.BytesIO(content))
        return "\n".join(p.text for p in document.paragraphs)
    return content.decode("utf-8", errors="ignore")


def extract_skills(text: str) -> list[str]:
    text_l = text.lower()
    found = []
    for skill in SKILL_LIBRARY:
        pattern = r"\b" + re.escape(skill).replace("\\ ", r"\s+") + r"\b"
        if re.search(pattern, text_l):
            found.append(skill.title() if skill != "ci/cd" else "CI/CD")
    return sorted(set(found))


def _lines_after_heading(text: str, heading: str, max_lines: int = 8) -> list[str]:
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    out: list[str] = []
    capture = False
    for line in lines:
        if heading.lower() in line.lower():
            capture = True
            continue
        if capture and re.match(r"^[A-Z][A-Za-z ]{2,30}:?$", line) and len(out) > 0:
            break
        if capture:
            out.append(line)
        if len(out) >= max_lines:
            break
    return out


def score_resume(text: str, skills: list[str]) -> tuple[float, list[str]]:
    score = 45.0
    recommendations: list[str] = []

    if len(skills) >= 6:
        score += 15
    else:
        recommendations.append("Add a clear Skills section with 6–10 role-specific tools.")

    if re.search(r"\b(project|projects)\b", text, flags=re.I):
        score += 10
    else:
        recommendations.append("Add 2–3 project bullets with tools, impact, and links.")

    if re.search(r"\b(\d+%|\d+\+|\d+x|\d+ users|\d+ images|\d+ records)\b", text, flags=re.I):
        score += 10
    else:
        recommendations.append("Add measurable impact: %, users, speed, accuracy, dataset size, or cost saved.")

    if re.search(r"\b(github|portfolio|linkedin|demo|deployed|deployment)\b", text, flags=re.I):
        score += 10
    else:
        recommendations.append("Add GitHub, portfolio, and deployment links.")

    if len(text.split()) > 250:
        score += 10
    else:
        recommendations.append("Resume looks too short. Add stronger bullets under projects and experience.")

    return min(score, 100.0), recommendations


def analyze_resume(filename: str, content: bytes) -> dict[str, Any]:
    text = extract_text_from_upload(filename, content)
    skills = extract_skills(text)
    score, recommendations = score_resume(text, skills)

    fallback = {
        "name": "Candidate",
        "education": _lines_after_heading(text, "education", 6),
        "skills": skills,
        "projects": _lines_after_heading(text, "projects", 8),
        "experience": _lines_after_heading(text, "experience", 8),
        "certifications": _lines_after_heading(text, "certifications", 5),
        "raw_text_preview": text[:1200],
    }

    system = "Extract structured resume data. Return valid JSON only."
    user = f"Resume text:\n{text[:7000]}\n\nReturn keys: name, education, skills, projects, experience, certifications."
    extracted = llm.json_complete(system, user, fallback)
    if not extracted.get("skills"):
        extracted["skills"] = skills

    return {
        "text": text,
        "score": score,
        "extracted": extracted,
        "recommendations": recommendations,
    }


def to_json(data: dict[str, Any]) -> str:
    return json.dumps(data, ensure_ascii=False)
