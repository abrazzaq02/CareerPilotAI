from __future__ import annotations

from ..services.llm_client import llm


def generate_cover_letter(candidate_name: str, role: str, company: str, resume_summary: str, job_description: str) -> str:
    fallback = f"""Dear Hiring Manager,

I am excited to apply for the {role} position at {company}. My background includes hands-on work with Python, AI systems, API development, and project-based learning, which fits well with the responsibilities described in your job posting.

In my recent work, I have focused on building practical AI applications that combine backend development, automation, and intelligent analysis. This has helped me develop the ability to understand a problem, design a working solution, and present it clearly to users.

What attracts me to {company} is the opportunity to contribute to real products while continuing to grow as an engineer. I would be glad to bring strong learning ability, consistency, and technical curiosity to your team.

Thank you for considering my application. I would welcome the opportunity to discuss how my skills can support your team.

Sincerely,
{candidate_name}
"""
    system = "Write concise, human, truthful internship cover letters. Avoid fake achievements."
    user = f"Candidate: {candidate_name}\nRole: {role}\nCompany: {company}\nResume summary: {resume_summary}\nJob description: {job_description[:3000]}"
    return llm.complete(system, user, fallback)
