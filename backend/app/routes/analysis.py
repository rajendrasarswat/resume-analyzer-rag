"""
Resume analysis endpoints (Phase 12).

POST /api/resume/{resume_id}/analyze?refresh=false
GET  /api/resume/{resume_id}/analyze
"""

from fastapi import APIRouter, Query

from app.models.schemas import ProjectItem, ResumeAnalysisResponse
from app.services.analysis_service import analyze_resume, get_analysis_cache_path

router = APIRouter(tags=["Analysis"])


@router.post("/resume/{resume_id}/analyze", response_model=ResumeAnalysisResponse)
async def run_resume_analysis(
    resume_id: str,
    refresh: bool = Query(False, description="Force re-run even if cached"),
) -> ResumeAnalysisResponse:
    """
    Extract ATS score, skills, projects, and experience summary using Gemini.

    Requires extracted resume text (upload + pipeline through extract step).
    """
    use_cache = not refresh
    was_cached = use_cache and get_analysis_cache_path(resume_id).exists()

    data = await analyze_resume(resume_id, use_cache=use_cache)

    return ResumeAnalysisResponse(
        resume_id=data["resume_id"],
        model=data["model"],
        ats_score=data["ats_score"],
        ats_feedback=data["ats_feedback"],
        skills=data["skills"],
        projects=[ProjectItem(**p) for p in data["projects"]],
        experience_summary=data["experience_summary"],
        cached=was_cached and not refresh,
        message="Analysis loaded from cache" if was_cached and not refresh else "Fresh analysis",
    )


@router.get("/resume/{resume_id}/analyze", response_model=ResumeAnalysisResponse)
async def get_resume_analysis(resume_id: str) -> ResumeAnalysisResponse:
    """Return cached analysis or 404-style error via analyze if missing."""
    return await run_resume_analysis(resume_id, refresh=False)
