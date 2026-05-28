"""
Turn text chunks into embedding vectors and cache them on disk.

Output files (per resume_id):
- uploads/{id}_embeddings.npy     → matrix shape (num_chunks, 384)
- uploads/{id}_embeddings_meta.json → model name, dimension, chunk count
"""

import json
from pathlib import Path

import numpy as np
from fastapi import HTTPException
from langchain_core.documents import Document

from app.config.settings import settings
from app.rag.embeddings import get_embedding_model
from app.services.chunk_service import get_chunks_cache_path


def get_embeddings_npy_path(resume_id: str) -> Path:
    return Path(settings.upload_dir) / f"{resume_id}_embeddings.npy"


def get_embeddings_meta_path(resume_id: str) -> Path:
    return Path(settings.upload_dir) / f"{resume_id}_embeddings_meta.json"


def load_chunks_from_cache(resume_id: str) -> list[Document]:
    """Reload chunked Documents from Phase 4 JSON cache."""
    cache_path = get_chunks_cache_path(resume_id)
    if not cache_path.exists():
        raise HTTPException(
            status_code=400,
            detail="No chunks found. Run POST /api/resume/{resume_id}/chunk first.",
        )

    raw = json.loads(cache_path.read_text(encoding="utf-8"))
    return [
        Document(page_content=item["content"], metadata=item.get("metadata", {}))
        for item in raw
    ]


def embed_resume_chunks(resume_id: str) -> tuple[np.ndarray, list[str], str]:
    """
    Embed all chunks for a resume.

    Returns:
        numpy array (n_chunks, dim), list of chunk texts, model name
    """
    chunks = load_chunks_from_cache(resume_id)
    texts = [c.page_content for c in chunks]

    if not texts:
        raise HTTPException(status_code=400, detail="Chunk list is empty.")

    model = get_embedding_model()
    model_name = settings.embedding_model

    # embed_documents = batch encode all chunk strings → list[list[float]]
    vectors = model.embed_documents(texts)
    matrix = np.array(vectors, dtype=np.float32)

    npy_path = get_embeddings_npy_path(resume_id)
    meta_path = get_embeddings_meta_path(resume_id)

    np.save(npy_path, matrix)
    meta_path.write_text(
        json.dumps(
            {
                "resume_id": resume_id,
                "model_name": model_name,
                "embedding_dimension": int(matrix.shape[1]),
                "chunk_count": int(matrix.shape[0]),
                "normalized": True,
            },
            indent=2,
        ),
        encoding="utf-8",
    )

    return matrix, texts, model_name
