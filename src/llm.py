"""LLM wrapper: skill extraction, tailored resume bullets, cover letters.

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
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
CLAUDE_MODEL = os.getenv("CLAUDE_MODEL", "claude-sonnet-5-5")

SKILL_SYSTEM_PROMPT = """You extract skills from {kind} text.
Return ONLY a JSON object, no prose and no markdown fences, in this shape:
{{"skills": ["python", "sql", "..."]}}
Rules:
- Include technical skills, tools, frameworks, and methods (e.g. "xgboost", "power bi", "rag").
- Use short lowercase names. Merge duplicates and obvious variants.
- Do not invent skills that are not in the text."""

BULLETS_SYSTEM_PROMPT = """You are a resume coach. Given a candidate's resume and a job description, \
write 5 to 7 tailored resume bullet points.
Rules:
- Use ONLY facts, tools, projects and numbers that appear in the resume. Never invent \
experience, employers, metrics or skills.
- Rewrite and reorder the candidate's real experience so it speaks to the job's priorities \
and keywords.
- Start each bullet with a strong action verb. Keep each under 30 words.
- Output plain text, one bullet per line, each starting with "- ".
- After the bullets, add a line "Gaps:" and then 2 to 3 lines naming skills from the job \
description that the resume does not show, each with one short suggestion for how to learn \
or demonstrate it."""

LETTER_SYSTEM_PROMPT = """You write concise, honest cover letters.
Rules:
- 3 short paragraphs, 200 to 250 words in total.
- Use ONLY facts that appear in the resume. Never invent experience, metrics or skills.
- Paragraph 1: the role and why the candidate fits. Paragraph 2: two or three real \
projects or experiences from the resume that match the job description. Paragraph 3: \
a short, confident close.
- If the company name is unknown, address the letter to "Hiring Manager" and do not \
write placeholders in square brackets.
- Output plain text only, no markdown, no subject line."""


def _parse_json(text: str) -> dict:
    text = text.strip()
    if text.startswith("```"):
        text = text.strip("`")
        text = text.removeprefix("json").strip()
    return json.loads(text)


def _ask_gemini(system: str, user: str, json_mode: bool) -> str:
    from google import genai
    from google.genai import types

    api_key = os.getenv("HUNT_API_KEY") or os.getenv("GEMINI_API_KEY")
    client = genai.Client(api_key=api_key)
    config = {"system_instruction": system}
    if json_mode:
        config["response_mime_type"] = "application/json"
    response = client.models.generate_content(
        model=GEMINI_MODEL,
        contents=user,
        config=types.GenerateContentConfig(**config),
    )
    return response.text or ""


def _ask_claude(system: str, user: str, max_tokens: int) -> str:
    from anthropic import Anthropic

    response = Anthropic().messages.create(  # reads ANTHROPIC_API_KEY
        model=CLAUDE_MODEL,
        max_tokens=max_tokens,
        system=system,
        messages=[{"role": "user", "content": user}],
    )
    return "".join(b.text for b in response.content if b.type == "text")


def _ask(system: str, user: str, json_mode: bool = False, max_tokens: int = 1500) -> str:
    if PROVIDER == "claude":
        return _ask_claude(system, user, max_tokens)
    return _ask_gemini(system, user, json_mode)


def extract_skills(text: str, kind: str = "resume") -> list[str]:
    """kind is 'resume' or 'job description'."""
    system = SKILL_SYSTEM_PROMPT.format(kind=kind)
    raw = _ask(system, text[:12000], json_mode=True, max_tokens=1000)
    skills = _parse_json(raw).get("skills", [])
    return sorted({s.strip().lower() for s in skills if s.strip()})


def tailor_bullets(resume_text: str, jd_text: str) -> str:
    user = f"RESUME:\n{resume_text[:10000]}\n\nJOB DESCRIPTION:\n{jd_text[:6000]}"
    return _ask(BULLETS_SYSTEM_PROMPT, user).strip()


def write_cover_letter(resume_text: str, jd_text: str, company: str = "", role: str = "") -> str:
    details = []
    if company:
        details.append(f"Company: {company}")
    if role:
        details.append(f"Role: {role}")
    header = "\n".join(details) if details else "Company and role: not given, infer the role from the job description."
    user = (
        f"{header}\n\nRESUME:\n{resume_text[:10000]}\n\nJOB DESCRIPTION:\n{jd_text[:6000]}"
    )
    return _ask(LETTER_SYSTEM_PROMPT, user).strip()