"""AI extraction service with a swappable provider interface."""
from __future__ import annotations
import json
import re
from abc import ABC, abstractmethod

from app.schemas.twilio import AIExtraction
from app.core.config import settings


class AIProvider(ABC):
    @abstractmethod
    def extract(self, prompt: str) -> AIExtraction:
        ...


class StubProvider(AIProvider):
    """Deterministic stub used during development / when no API key is configured."""

    def extract(self, prompt: str) -> AIExtraction:
        lower = prompt.lower()
        urgency = "high" if any(w in lower for w in ["emergency", "asap", "urgent", "leak", "flooding", "flood"]) else "medium"
        service = ""
        for kw in ["roof", "plumb", "hvac", "electric", "pest", "landscap", "paint", "floor"]:
            if kw in lower:
                service = kw + "ing" if not lower.count(kw + "ing") else kw
                break

        zip_match = re.search(r"\b(\d{5})\b", prompt)
        zip_code = zip_match.group(1) if zip_match else ""

        return AIExtraction(
            service_type=service or "general service",
            urgency=urgency,
            location_text="",
            zip_code=zip_code,
            qualified=True,
            qualification_score=75.0,
            summary="Caller needs local service assistance. Details extracted from SMS conversation.",
            suggested_owner_reply="Thanks for reaching out! We'd love to help. Can we give you a call in the next 10 minutes to discuss your needs?",
            next_question="",
        )


class OpenAIProvider(AIProvider):
    def extract(self, prompt: str) -> AIExtraction:
        import httpx

        headers = {
            "Authorization": f"Bearer {settings.OPENAI_API_KEY}",
            "Content-Type": "application/json",
        }
        body = {
            "model": "gpt-4o-mini",
            "response_format": {"type": "json_object"},
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.2,
        }
        resp = httpx.post("https://api.openai.com/v1/chat/completions", json=body, headers=headers, timeout=30)
        resp.raise_for_status()
        content = resp.json()["choices"][0]["message"]["content"]
        data = json.loads(content)
        return AIExtraction(**data)


class AnthropicProvider(AIProvider):
    def extract(self, prompt: str) -> AIExtraction:
        import httpx

        headers = {
            "x-api-key": settings.ANTHROPIC_API_KEY,
            "anthropic-version": "2023-06-01",
            "Content-Type": "application/json",
        }
        body = {
            "model": "claude-haiku-4-5-20251001",
            "max_tokens": 1024,
            "messages": [{"role": "user", "content": prompt}],
        }
        resp = httpx.post("https://api.anthropic.com/v1/messages", json=body, headers=headers, timeout=30)
        resp.raise_for_status()
        content = resp.json()["content"][0]["text"]
        # Extract JSON from the response
        match = re.search(r"\{.*\}", content, re.DOTALL)
        data = json.loads(match.group()) if match else {}
        return AIExtraction(**data)


def get_provider() -> AIProvider:
    if settings.AI_PROVIDER == "openai" and settings.OPENAI_API_KEY:
        return OpenAIProvider()
    if settings.AI_PROVIDER == "anthropic" and settings.ANTHROPIC_API_KEY:
        return AnthropicProvider()
    return StubProvider()


def build_extraction_prompt(
    business_name: str,
    niche: str | None,
    service_area: str | None,
    intake_prompt: str | None,
    conversation: list[dict],
) -> str:
    history = "\n".join(
        f"{'CALLER' if m['direction'] == 'inbound' else 'BUSINESS'}: {m['body']}"
        for m in conversation
    )
    return f"""You are an AI assistant helping a local service business called "{business_name}" ({niche or 'general services'}) that serves {service_area or 'local area'}.

Your job is to analyze the SMS conversation below and extract structured lead information.

{f'Business intake guidance: {intake_prompt}' if intake_prompt else ''}

SMS Conversation:
{history}

Return ONLY a valid JSON object with exactly these fields:
{{
  "lead_name": null or string,
  "service_type": string (e.g. "roof leak", "plumbing", "HVAC"),
  "urgency": "low" | "medium" | "high" | "unknown",
  "location_text": string (city, neighborhood, or address mentioned),
  "zip_code": string or "",
  "budget_signal": string or "",
  "qualified": boolean,
  "qualification_score": number 0-100,
  "summary": string (1-2 sentences for the business owner),
  "suggested_owner_reply": string (a helpful SMS reply the owner could send),
  "next_question": string (next intake question to ask, or "" if enough info collected)
}}"""
