"""
HuggingFace embedding model via LangChain.

What is an embedding?
- A list of numbers (vector) that represents the *meaning* of text.
- Similar meaning → vectors point in similar directions in high-dimensional space.

Model: all-MiniLM-L6-v2 (384 dimensions, small, free, runs on CPU).
"""

from functools import lru_cache

from langchain_community.embeddings import HuggingFaceEmbeddings

from app.config.settings import settings


@lru_cache
def get_embedding_model() -> HuggingFaceEmbeddings:
    """
    Load the model once per server process (expensive download + load).

    normalize_embeddings=True → unit-length vectors, ideal for cosine similarity.
    """
    return HuggingFaceEmbeddings(
        model_name=settings.embedding_model,
        model_kwargs={"device": settings.embedding_device},
        encode_kwargs={"normalize_embeddings": True},
    )
