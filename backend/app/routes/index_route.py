"""
Store resume vectors in ChromaDB.

POST /api/resume/{resume_id}/index   — build vector index
GET  /api/resume/{resume_id}/index   — check index status
"""

from fastapi import APIRouter

from app.config.settings import settings
from app.models.schemas import IndexResponse, IndexStatusResponse
from app.services.vector_store_service import get_index_status, index_resume

router = APIRouter(tags=["Vector DB"])


@router.post("/resume/{resume_id}/index", response_model=IndexResponse)
async def build_vector_index(resume_id: str) -> IndexResponse:
    count, collection_name, used_precomputed = index_resume(resume_id)

    return IndexResponse(
        resume_id=resume_id,
        collection_name=collection_name,
        document_count=count,
        chroma_persist_dir=settings.chroma_persist_dir,
        used_precomputed_embeddings=used_precomputed,
        message="Vectors stored in ChromaDB. Similarity search in Phase 7.",
    )


@router.get("/resume/{resume_id}/index", response_model=IndexStatusResponse)
async def vector_index_status(resume_id: str) -> IndexStatusResponse:
    status = get_index_status(resume_id)
    return IndexStatusResponse(**status)
