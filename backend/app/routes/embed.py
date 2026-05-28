"""
Generate HuggingFace embeddings for resume chunks.

POST /api/resume/{resume_id}/embed

First request may take 1–3 minutes while the model downloads from HuggingFace.
"""

from fastapi import APIRouter

from app.config.settings import settings
from app.models.schemas import EmbedResponse
from app.services.embedding_service import embed_resume_chunks

router = APIRouter(tags=["Embeddings"])

PREVIEW_DIMS = 8


@router.post("/resume/{resume_id}/embed", response_model=EmbedResponse)
async def embed_resume(resume_id: str) -> EmbedResponse:
    matrix, _texts, model_name = embed_resume_chunks(resume_id)

    first_vector = matrix[0].tolist()
    preview = [round(v, 4) for v in first_vector[:PREVIEW_DIMS]]

    return EmbedResponse(
        resume_id=resume_id,
        model_name=model_name,
        embedding_dimension=int(matrix.shape[1]),
        chunk_count=int(matrix.shape[0]),
        sample_vector_preview=preview,
        cached_embeddings_path=f"{settings.upload_dir}/{resume_id}_embeddings.npy",
        cached_meta_path=f"{settings.upload_dir}/{resume_id}_embeddings_meta.json",
        message="Embeddings saved. Vector DB storage in Phase 6.",
    )
