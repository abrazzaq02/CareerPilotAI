from __future__ import annotations

import re
from collections import Counter
from typing import Any

from .resume_agent import SKILL_LIBRARY
from ..services.llm_client import llm

ACTION_VERBS = ["developed", "built", "implemented", "designed", "deployed", "optimized", "automated", "integrated"]


def normalize_terms(text: str) -> set[str]:
    text_l = text.lower()
    terms = set()
    for skill in SKILL_LIBRARY:
        if skill in text_l:
            terms.add(skill.title() if skill != "ci/cd" else "CI/CD")
    # capture common capitalized tech abbreviations
    for token in re.findall(r"\b[A-Za-z][A-Za-z0-9+.#/-]{1,20}\b", text):
        if token.lower() in {"api", "apis", "rest", "aws", "docker", "kubernetes", "tensorflow", "pytorch"}:
            terms.add(token.upper() if len(token) <= 4 else token)
    return terms


def extract_keywords(job_description: str, limit: int = 16) -> list[str]:
    jd = job_description.lower()
    words = re.findall(r"\b[a-z][a-z0-9+.#-]{2,}\b", jd)
    stop = {"the", "and", "for", "with", "you", "our", "are", "will", "this", "that", "from", "have", "has", "intern", "role", "team"}
    counts = Counter(w for w in words if w not in stop)
    tech_terms = normalize_terms(job_description)
    combined = list(tech_terms)
    for word, _ in counts.most_common(limit):
        label = word.upper() if word in {"api", "aws", "sql"} else word.title()
        if label not in combined:
            combined.append(label)
    return combined[:limit]


def match_resume_to_job(resume_text: str, job_description: str) -> dict[str, Any]:
    resume_terms = normalize_terms(resume_text)
    job_terms = normalize_terms(job_description)
    keywords = extract_keywords(job_description)

    if not job_terms:
        job_terms = set(keywords[:8])

    found = sorted(resume_terms.intersection(job_terms))
    missing = sorted(job_terms.difference(resume_terms))

    keyword_hits = sum(1 for k in keywords if k.lower() in resume_text.lower())
    base = 45
    skill_score = 40 * (len(found) / max(1, len(job_terms)))
    keyword_score = 15 * (keyword_hits / max(1, len(keywords)))
    score = round(min(100, base + skill_score + keyword_score), 1)

    recommendations = []
    if missing:
        recommendations.append("Add missing job keywords naturally: " + ", ".join(missing[:5]))
    if not re.search(r"\b\d+(%|\+|x| users| projects| images| records)\b", resume_text.lower()):
        recommendations.append("Quantify achievements with numbers to improve ATS and recruiter impact.")
    if not any(v in resume_text.lower() for v in ACTION_VERBS):
        recommendations.append("Start bullets with strong action verbs such as Developed, Automated, Optimized, Integrated.")

    return {
        "match_score": score,
        "found_skills": found,
        "missing_skills": missing,
        "ats_keywords": keywords,
        "recommendations": recommendations,
    }


def optimize_bullets(resume_bullets: list[str], job_description: str) -> list[dict[str, str]]:
    keywords = ", ".join(extract_keywords(job_description, 10))
    fallback = []
    for bullet in resume_bullets:
        clean = bullet.strip(" -•")
        if not clean:
            continue
        optimized = clean
        if not re.match(r"^(Developed|Built|Implemented|Designed|Deployed|Optimized|Automated|Integrated)\b", optimized, re.I):
            optimized = "Developed " + optimized[0].lower() + optimized[1:]
        if not re.search(r"\b\d+(%|\+|x| users| records| images| APIs?)\b", optimized):
            optimized += " with measurable improvements in reliability, speed, and user experience."
        fallback.append({"before": clean, "after": optimized})

    system = "Rewrite resume bullets for ATS. Return JSON list with before and after. Keep truthful and do not invent impossible claims."
    user = f"Job keywords: {keywords}\nBullets: {resume_bullets}"
    data = llm.json_complete(system, user, {"items": fallback})
    return data.get("items", fallback)
