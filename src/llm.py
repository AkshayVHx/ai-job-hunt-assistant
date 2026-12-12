"""LLM wrapper for structured skill extraction.

Default provider: Gemini (free tier). Switch to Claude by setting
LLM_PROVIDER=claude in .env.
"""
import json
import os

from dotenv import load_dotenv

load_dotenv()

PROVIDER = os.getenv("LLM_PROVIDER", "gemini").lower()

# Model names change often. If you get a "model not found" error, check
# aistudio.google.com for a current free Flash model and set GEMINI_MODEL in .env.
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-flash-latest")
CLAUDE_MODEL = os.getenv("CLAUDE_MODEL", "claude-sonnet-5-5")

SKILL_SYSTEM_PROMPT = """You extract skills from {kind} text.
Return ONLY a JSON object, no prose and no markdown fences, in this shape:
{{"skills": ["python", "sql", "..."]}}
Rules:
- Include technical skills, tools, frameworks, and methods (e.g. "xgboost", "power bi", "rag").
- Use short lowercase names. Merge duplicates and obvious variants.
- Do not invent skills that are not in the text."""


def _parse_json(text: str) -> dict:
    text = text.strip()
    if text.startswith("```"):
        text = text.strip("`")
        text = text.removeprefix("json").strip()
    return json.loads(text)


def _ask_gemini(system: str, user: str) -> str:
    from google import genai
    from google.genai import types

    client = genai.Client(api_key=os.getenv("HUNT_API_KEY"))
    response = client.models.generate_content(
        model=GEMINI_MODEL,
        contents=user,
        config=types.GenerateContentConfig(
            system_instruction=system,
            response_mime_type="application/json",
        ),
    )
    return response.text or ""


def _ask_claude(system: str, user: str) -> str:
    from anthropic import Anthropic

    response = Anthropic().messages.create(  # reads ANTHROPIC_API_KEY
        model=CLAUDE_MODEL,
        max_tokens=1000,
        system=system,
        messages=[{"role": "user", "content": user}],
    )
    return "".join(b.text for b in response.content if b.type == "text")


def extract_skills(text: str, kind: str = "resume") -> list[str]:
    """kind is 'resume' or 'job description'."""
    system = SKILL_SYSTEM_PROMPT.format(kind=kind)
    user = text[:12000]
    raw = _ask_claude(system, user) if PROVIDER == "claude" else _ask_gemini(system, user)
    skills = _parse_json(raw).get("skills", [])
    return sorted({s.strip().lower() for s in skills if s.strip()})