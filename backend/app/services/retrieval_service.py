"""
Retrieval service — question → relevant resume chunks.
"""

from fastapi import HTTPException

from app.config.settings import settings
from app.rag.retriever import similarity_search
from app.services.vector_store_service import get_index_status


def retrieve_chunks(resume_id: str, query: str, top_k: int | None = None) -> list[dict]:
    """
    Run similarity search and format results for the API response.
    """
    query = query.strip()
    if not query:
        raise HTTPException(status_code=400, detail="Query cannot be empty.")

    status = get_index_status(resume_id)
    if not status.get("indexed"):
        raise HTTPException(
            status_code=400,
            detail="Resume not indexed. Run POST /api/resume/{resume_id}/index first.",
        )

    k = top_k or settings.retrieval_top_k
    k = max(1, min(k, 10))  # safety cap

    raw_results = similarity_search(resume_id, query, top_k=k)

    formatted: list[dict] = []
    for rank, (doc, score) in enumerate(raw_results, start=1):
        formatted.append(
            {
                "rank": rank,
                "chunk_index": doc.metadata.get("chunk_index"),
                "content": doc.page_content,
                "score": round(float(score), 4),
                "metadata": doc.metadata,
            }
        )

    return formatted
