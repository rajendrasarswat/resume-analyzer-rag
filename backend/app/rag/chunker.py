"""
Text chunking with LangChain RecursiveCharacterTextSplitter.

Splits long resume text into smaller overlapping pieces for:
- fitting LLM context windows (Phase 13 concept)
- precise vector search in later phases (one skill per chunk, etc.)
"""

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter


def create_text_splitter(
    chunk_size: int,
    chunk_overlap: int,
) -> RecursiveCharacterTextSplitter:
    """
    RecursiveCharacterTextSplitter tries separators in order:
    \\n\\n → \\n → ". " → space → character

    That keeps paragraphs/sentences intact when possible (smarter than fixed cuts).
    """
    return RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        length_function=len,  # measure size in characters (beginner-friendly)
        separators=["\n\n", "\n", ". ", " ", ""],
    )


def chunk_documents(
    documents: list[Document],
    chunk_size: int,
    chunk_overlap: int,
) -> list[Document]:
    """Split one or more Documents into smaller Documents with copied/extended metadata."""
    splitter = create_text_splitter(chunk_size, chunk_overlap)
    return splitter.split_documents(documents)
