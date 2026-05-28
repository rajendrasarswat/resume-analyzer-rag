"""
ChromaDB vector store via LangChain.

Chroma = vector database that stores:
- document text
- embedding vectors
- metadata (resume_id, chunk_index, etc.)

Similarity search in Phase 7 uses this store.
"""

from pathlib import Path

import chromadb
from langchain_chroma import Chroma

from app.config.settings import settings
from app.rag.embeddings import get_embedding_model


def get_collection_name(resume_id: str) -> str:
    """Chroma collection names: letters, numbers, underscores only."""
    return f"resume_{resume_id.replace('-', '_')}"


def get_chroma_persist_path() -> Path:
    path = Path(settings.chroma_persist_dir)
    path.mkdir(parents=True, exist_ok=True)
    return path


def delete_collection(resume_id: str) -> None:
    """Remove old index before re-indexing (avoids duplicate chunks)."""
    client = chromadb.PersistentClient(path=str(get_chroma_persist_path()))
    name = get_collection_name(resume_id)
    try:
        client.delete_collection(name)
    except Exception:
        pass


def get_vector_store(resume_id: str) -> Chroma:
    """
    Open an existing Chroma collection for a resume.

    Used in Phase 7 retrieval — must call index_resume first.
    """
    return Chroma(
        collection_name=get_collection_name(resume_id),
        embedding_function=get_embedding_model(),
        persist_directory=str(get_chroma_persist_path()),
    )
