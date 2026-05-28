"""
Resume analysis: ATS score, skills, projects, experience summary.

Uses Gemini on full extracted text (not RAG chunks) for structured overview.
"""

import json
import re
from pathlib import Path

from fastapi import HTTPException

from app.config.settings import settings
from app.rag.prompts import ANALYSIS_PROMPT
from app.services.llm_service import generate_reply
from app.services.pdf_service import get_parsed_text_path


def get_analysis_cache_path(resume_id: str) -> Path:
    return Path(settings.upload_dir) / f"{resume_id}_analysis.json"


def load_resume_text(resume_id: str) -> str:
    path = get_parsed_text_path(resume_id)
    if not path.exists():
        raise HTTPException(
            status_code=400,
            detail="Resume text not found. Complete upload + extract first.",
        )
    text = path.read_text(encoding="utf-8").strip()
    if not text:
        raise HTTPException(status_code=400, detail="Resume text is empty.")
    return text


def _parse_json_from_llm(raw: str) -> dict:
    """Extract JSON object from LLM response (handles extra text)."""
    raw = raw.strip()
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        match = re.search(r"\{[\s\S]*\}", raw)
        if match:
            return json.loads(match.group())
        raise HTTPException(
            status_code=502,
            detail="Could not parse analysis JSON from Gemini. Try again.",
        ) from None


def _normalize_analysis(data: dict) -> dict:
    """Validate and clean parsed analysis."""
    ats = data.get("ats_score", 0)
    try:
        ats = max(0, min(100, int(ats)))
    except (TypeError, ValueError):
        ats = 0

    skills = data.get("skills") or []
    if not isinstance(skills, list):
        skills = []
    skills = [str(s).strip() for s in skills if str(s).strip()][:30]

    projects = data.get("projects") or []
    if not isinstance(projects, list):
        projects = []
    clean_projects = []
    for p in projects[:15]:
        if isinstance(p, dict):
            clean_projects.append(
                {
                    "name": str(p.get("name", "Untitled")).strip() or "Untitled",
                    "description": str(p.get("description", "")).strip(),
                }
            )

    feedback = data.get("ats_feedback") or []
    if not isinstance(feedback, list):
        feedback = []
    feedback = [str(f).strip() for f in feedback if str(f).strip()][:8]

    summary = str(data.get("experience_summary", "")).strip() or "No experience summary extracted."

    return {
        "ats_score": ats,
        "ats_feedback": feedback,
        "skills": skills,
        "projects": clean_projects,
        "experience_summary": summary,
    }


async def analyze_resume(resume_id: str, use_cache: bool = True) -> dict:
    """
    Run Gemini analysis on full resume text. Optionally return cached result.
    """
    cache_path = get_analysis_cache_path(resume_id)
    if use_cache and cache_path.exists():
        return json.loads(cache_path.read_text(encoding="utf-8"))

    resume_text = load_resume_text(resume_id)
    # Truncate very long resumes to stay within token limits (~12k chars safe)
    if len(resume_text) > 12000:
        resume_text = resume_text[:12000] + "\n\n[... truncated for analysis ...]"

    prompt = ANALYSIS_PROMPT.format(resume_text=resume_text)
    raw_reply, model_name = await generate_reply(prompt)
    parsed = _normalize_analysis(_parse_json_from_llm(raw_reply))

    result = {
        "resume_id": resume_id,
        "model": model_name,
        **parsed,
    }
    cache_path.write_text(json.dumps(result, indent=2), encoding="utf-8")
    return result
