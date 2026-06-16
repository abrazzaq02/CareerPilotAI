from __future__ import annotations

from typing import Any
from ..services.llm_client import llm


def generate_mock_interview(role: str, skills: list[str], difficulty: str = "Internship") -> dict[str, Any]:
    skill_text = ", ".join(skills[:8]) or "Python, APIs, Machine Learning"
    fallback = {
        "role": role,
        "difficulty": difficulty,
        "questions": [
            f"Explain one project where you used {skills[0] if skills else 'Python'} to solve a real problem.",
            "What is the difference between supervised and unsupervised learning?",
            "How would you design a REST API for a resume analyzer?",
            "How do you evaluate whether an AI output is useful and safe?",
            "Tell me about a time you improved a project after feedback.",
        ],
    }
    system = "Generate internship mock interview questions. Return valid JSON with role, difficulty, questions."
    user = f"Role: {role}\nSkills: {skill_text}\nDifficulty: {difficulty}"
    return llm.json_complete(system, user, fallback)


def evaluate_answer(question: str, answer: str, role: str) -> dict[str, Any]:
    fallback = {
        "technical_accuracy": 7,
        "communication": 7,
        "confidence": 7,
        "overall": 7.0,
        "feedback": "Good start. Improve by adding a concrete example, a technical detail, and a measurable result.",
        "better_answer": "A stronger answer would define the concept, explain how you used it in a project, and mention the result or learning outcome.",
    }
    system = "Evaluate an interview answer for an internship candidate. Return valid JSON."
    user = f"Role: {role}\nQuestion: {question}\nAnswer: {answer}\nKeys: technical_accuracy, communication, confidence, overall, feedback, better_answer"
    return llm.json_complete(system, user, fallback)
