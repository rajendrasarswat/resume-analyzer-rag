"""
Retrieval = find the most relevant resume chunks for a user question.

How it works internally:
1. Embed the question → query vector (same model as chunks)
2. Compare query vector to all chunk vectors in Chroma (cosine similarity)
3. Return top-k closest chunks (lowest distance / highest similarity)
"""

from langchain_core.documents import Document

from app.rag.vector_store import get_vector_store


def similarity_search(
    resume_id: str,
    query: str,
    top_k: int = 4,
) -> list[tuple[Document, float]]:
    """
    Search Chroma for chunks semantically similar to `query`.

    Returns list of (Document, score). Score is distance — **lower = more similar**
    for Chroma's default distance metric.
    """
    store = get_vector_store(resume_id)
    return store.similarity_search_with_score(query, k=top_k)
