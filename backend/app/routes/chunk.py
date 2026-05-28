"""
Split extracted resume text into overlapping chunks.

POST /api/resume/{resume_id}/chunk
"""

from fastapi import APIRouter

from app.config.settings import settings
from app.models.schemas import ChunkPreview, ChunkResponse
from app.services.chunk_service import chunk_resume

router = APIRouter(tags=["Chunk"])

PREVIEW_LEN = 200
MAX_SAMPLES = 5


@router.post("/resume/{resume_id}/chunk", response_model=ChunkResponse)
async def chunk_resume_text(resume_id: str) -> ChunkResponse:
    chunks = chunk_resume(resume_id)

    samples: list[ChunkPreview] = []
    for chunk in chunks[:MAX_SAMPLES]:
        idx = chunk.metadata.get("chunk_index", len(samples))
        text = chunk.page_content
        preview = text[:PREVIEW_LEN] + ("..." if len(text) > PREVIEW_LEN else "")
        samples.append(
            ChunkPreview(
                index=idx,
                char_count=len(text),
                preview=preview,
                metadata=chunk.metadata,
            )
        )

    total_chars = sum(len(c.page_content) for c in chunks)

    return ChunkResponse(
        resume_id=resume_id,
        chunk_count=len(chunks),
        chunk_size=settings.chunk_size,
        chunk_overlap=settings.chunk_overlap,
        total_characters=total_chars,
        sample_chunks=samples,
        cached_chunks_path=f"{settings.upload_dir}/{resume_id}_chunks.json",
        message="Chunks ready for embeddings in Phase 5.",
    )
