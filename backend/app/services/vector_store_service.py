"""
Index resume chunks + embeddings into ChromaDB.
"""

import json
from pathlib import Path

import numpy as np
from fastapi import HTTPException

from app.config.settings import settings
from app.rag.vector_store import (
    delete_collection,
    get_chroma_persist_path,
    get_collection_name,
    get_vector_store,
)
from langchain_chroma import Chroma

from app.rag.embeddings import get_embedding_model
from app.services.embedding_service import get_embeddings_npy_path, load_chunks_from_cache


def get_index_meta_path(resume_id: str) -> Path:
    return Path(settings.upload_dir) / f"{resume_id}_index_meta.json"


def collection_exists(resume_id: str) -> bool:
    meta = get_index_meta_path(resume_id)
    if not meta.exists():
        return False
    store = get_vector_store(resume_id)
    return store._collection.count() > 0


def index_resume(resume_id: str) -> tuple[int, str, bool]:
    """
    Store chunks in Chroma.

    If Phase 5 .npy exists → insert precomputed embeddings (faster).
    Otherwise → Chroma embeds via HuggingFace on insert.

    Returns:
        document_count, collection_name, used_precomputed_embeddings
    """
    chunks = load_chunks_from_cache(resume_id)
    texts = [c.page_content for c in chunks]
    metadatas = [
        {**chunk.metadata, "resume_id": resume_id, "chunk_index": i}
        for i, chunk in enumerate(chunks)
    ]
    ids = [f"{resume_id}_{i}" for i in range(len(chunks))]

    delete_collection(resume_id)
    persist_path = get_chroma_persist_path()
    collection_name = get_collection_name(resume_id)
    embedding_fn = get_embedding_model()

    npy_path = get_embeddings_npy_path(resume_id)
    used_precomputed = npy_path.exists()

    if used_precomputed:
        matrix = np.load(npy_path)
        if matrix.shape[0] != len(chunks):
            raise HTTPException(
                status_code=400,
                detail="Embeddings count does not match chunks. Re-run embed then index.",
            )

        store = Chroma(
            collection_name=collection_name,
            embedding_function=embedding_fn,
            persist_directory=str(persist_path),
        )
        store._collection.add(
            ids=ids,
            embeddings=matrix.tolist(),
            documents=texts,
            metadatas=metadatas,
        )
        count = store._collection.count()
    else:
        store = Chroma.from_documents(
            documents=chunks,
            embedding=embedding_fn,
            collection_name=collection_name,
            persist_directory=str(persist_path),
        )
        count = store._collection.count()

    get_index_meta_path(resume_id).write_text(
        json.dumps(
            {
                "resume_id": resume_id,
                "collection_name": collection_name,
                "document_count": count,
                "chroma_persist_dir": str(persist_path),
                "used_precomputed_embeddings": used_precomputed,
            },
            indent=2,
        ),
        encoding="utf-8",
    )

    return count, collection_name, used_precomputed


def get_index_status(resume_id: str) -> dict:
    """Return indexing metadata for a resume."""
    meta_path = get_index_meta_path(resume_id)
    if not meta_path.exists():
        return {
            "resume_id": resume_id,
            "indexed": False,
            "document_count": 0,
        }

    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    try:
        store = get_vector_store(resume_id)
        live_count = store._collection.count()
    except Exception:
        live_count = 0

    return {
        "resume_id": resume_id,
        "indexed": live_count > 0,
        "document_count": live_count,
        "collection_name": meta.get("collection_name"),
        "chroma_persist_dir": meta.get("chroma_persist_dir"),
        "used_precomputed_embeddings": meta.get("used_precomputed_embeddings"),
    }
