"""
Gemini LLM test endpoints (Phase 8).

POST /api/llm/test   — send a message, get a reply (no RAG)
GET  /api/llm/status — check if API key is configured
"""

from fastapi import APIRouter

from app.config.settings import settings
from app.models.schemas import LLMStatusResponse, LLMTestRequest, LLMTestResponse
from app.services.llm_service import generate_reply, is_llm_configured

router = APIRouter(tags=["LLM"])


@router.get("/llm/status", response_model=LLMStatusResponse)
async def llm_status() -> LLMStatusResponse:
    configured = is_llm_configured()
    return LLMStatusResponse(
        configured=configured,
        model=settings.gemini_model,
        message="API key found" if configured else "Set GOOGLE_API_KEY in backend/.env",
    )


@router.post("/llm/test", response_model=LLMTestResponse)
async def test_llm(body: LLMTestRequest) -> LLMTestResponse:
    """
    Simple Gemini chat — proves the API key and model work.

    This does NOT use your resume yet. Phase 9 combines retrieval + this LLM.
    """
    reply, model = await generate_reply(body.message)
    return LLMTestResponse(
        reply=reply,
        model=model,
        message=f"Success via model: {model}",
    )
