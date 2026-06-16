from __future__ import annotations

import json
from typing import Any
from openai import OpenAI
from ..config import get_settings

settings = get_settings()


class LLMClient:
    """Tiny wrapper with a safe fallback so the project runs without paid keys."""

    def __init__(self) -> None:
        self.enabled = bool(settings.openai_api_key)
        self.client = OpenAI(api_key=settings.openai_api_key) if self.enabled else None
        self.model = settings.openai_model

    def complete(self, system: str, user: str, fallback: str) -> str:
        if not self.enabled or self.client is None:
            return fallback
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system},
                    {"role": "user", "content": user},
                ],
                temperature=0.35,
            )
            return response.choices[0].message.content or fallback
        except Exception:
            return fallback

    def json_complete(self, system: str, user: str, fallback: dict[str, Any]) -> dict[str, Any]:
        text = self.complete(system, user, json.dumps(fallback))
        try:
            return json.loads(text)
        except Exception:
            return fallback


llm = LLMClient()
