"""
Similarity search / retrieval over indexed resume chunks.

POST /api/resume/{resume_id}/retrieve
"""

from fastapi import APIRouter

from app.config.settings import settings
from app.models.schemas import RetrieveRequest, RetrieveResponse, RetrievedChunk
from app.services.retrieval_service import retrieve_chunks

router = APIRouter(tags=["Retrieval"])


@router.post("/resume/{resume_id}/retrieve", response_model=RetrieveResponse)
async def retrieve_resume_context(
    resume_id: str,
    body: RetrieveRequest,
) -> RetrieveResponse:
    """
    Given a question, return the top-k resume chunks Chroma thinks are most relevant.

    This is the **Retrieval** step in RAG — no LLM answer yet (Phase 8–9).
    """
    top_k = body.top_k or settings.retrieval_top_k
    results = retrieve_chunks(resume_id, body.query, top_k=top_k)

    return RetrieveResponse(
        resume_id=resume_id,
        query=body.query.strip(),
        top_k=top_k,
        results=[RetrievedChunk(**r) for r in results],
    )
