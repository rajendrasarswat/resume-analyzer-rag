"""
Embedding models for vector search.

- huggingface: local MiniLM (needs PyTorch, ~500MB+ RAM) — best for local dev
- gemini: Google API embeddings (lightweight) — best for Render free tier
"""

from functools import lru_cache
from typing import Any

from app.config.settings import settings


@lru_cache
def get_embedding_model() -> Any:
    """
    Return a LangChain Embeddings instance (same interface for Chroma + indexing).

    Set EMBEDDING_PROVIDER=gemini on Render to avoid out-of-memory errors.
    """
    provider = settings.embedding_provider.lower().strip()

    if provider == "gemini":
        if not settings.google_api_key:
            raise ValueError(
                "EMBEDDING_PROVIDER=gemini requires GOOGLE_API_KEY in environment."
            )
        from langchain_google_genai import GoogleGenerativeAIEmbeddings

        return GoogleGenerativeAIEmbeddings(
            model=settings.gemini_embedding_model,
            google_api_key=settings.google_api_key,
        )

    # Default: local HuggingFace (development)
    from langchain_community.embeddings import HuggingFaceEmbeddings

    return HuggingFaceEmbeddings(
        model_name=settings.embedding_model,
        model_kwargs={"device": settings.embedding_device},
        encode_kwargs={"normalize_embeddings": True},
    )
