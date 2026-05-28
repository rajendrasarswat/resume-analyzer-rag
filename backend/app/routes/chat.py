"""
RAG chat — ask questions about an indexed resume.

POST /api/resume/{resume_id}/chat
"""

from fastapi import APIRouter

from app.models.schemas import ChatRequest, ChatResponse, ChatSourceChunk
from app.services.rag_service import chat_with_resume

router = APIRouter(tags=["RAG Chat"])


@router.post("/resume/{resume_id}/chat", response_model=ChatResponse)
async def resume_chat(resume_id: str, body: ChatRequest) -> ChatResponse:
    """
    Full RAG pipeline:
      1. Retrieve relevant chunks (Chroma + embeddings)
      2. Build prompt with resume context
      3. Generate answer (Gemini)
    """
    answer, model, sources = await chat_with_resume(
        resume_id,
        body.question,
        top_k=body.top_k,
    )

    return ChatResponse(
        resume_id=resume_id,
        question=body.question.strip(),
        answer=answer,
        model=model,
        sources=[
            ChatSourceChunk(
                rank=s["rank"],
                chunk_index=s.get("chunk_index"),
                content=s["content"],
                score=s["score"],
            )
            for s in sources
        ],
    )
