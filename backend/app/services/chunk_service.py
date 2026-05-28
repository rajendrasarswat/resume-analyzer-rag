"""
Chunk extracted resume text and cache results for embedding (Phase 5+).
"""

import json
from pathlib import Path

from fastapi import HTTPException
from langchain_core.documents import Document

from app.config.settings import settings
from app.rag.chunker import chunk_documents
from app.services.pdf_service import get_parsed_text_path


def get_chunks_cache_path(resume_id: str) -> Path:
    return Path(settings.upload_dir) / f"{resume_id}_chunks.json"


def load_extracted_text(resume_id: str) -> str:
    txt_path = get_parsed_text_path(resume_id)
    if not txt_path.exists():
        raise HTTPException(
            status_code=400,
            detail="No extracted text found. Run POST /api/resume/{resume_id}/extract first.",
        )
    return txt_path.read_text(encoding="utf-8")


def chunk_resume(resume_id: str) -> list[Document]:
    """
    Load .txt from Phase 3 → split into chunks → save JSON cache.
    """
    full_text = load_extracted_text(resume_id)

    source_doc = Document(
        page_content=full_text,
        metadata={"resume_id": resume_id, "source": "parsed_txt"},
    )

    chunks = chunk_documents(
        [source_doc],
        chunk_size=settings.chunk_size,
        chunk_overlap=settings.chunk_overlap,
    )

    # LangChain adds chunk index in metadata when splitting
    for i, chunk in enumerate(chunks):
        chunk.metadata["chunk_index"] = i
        chunk.metadata["resume_id"] = resume_id

    cache_path = get_chunks_cache_path(resume_id)
    cache_data = [
        {
            "index": i,
            "content": c.page_content,
            "metadata": c.metadata,
            "char_count": len(c.page_content),
        }
        for i, c in enumerate(chunks)
    ]
    cache_path.write_text(json.dumps(cache_data, indent=2), encoding="utf-8")

    return chunks
