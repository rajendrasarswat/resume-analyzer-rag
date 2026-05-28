"""
LangChain PDF loader — turns a PDF file into Document objects.

What is a Document?
- A small container: page_content (text) + metadata (page number, source file)
- LangChain uses Documents everywhere: chunking, embeddings, retrieval

What is PyPDFLoader?
- A "loader" in LangChain = read raw data source → list[Document]
- PyPDF reads text layer from PDF (not OCR for scanned images)
"""

from pathlib import Path

from langchain_community.document_loaders import PyPDFLoader
from langchain_core.documents import Document


def load_pdf_as_documents(pdf_path: Path) -> list[Document]:
    """
    Load one PDF and return one Document per page (PyPDFLoader default).

    metadata example: {"source": "...", "page": 0}
    """
    loader = PyPDFLoader(str(pdf_path))
    return loader.load()


def merge_documents_text(documents: list[Document]) -> str:
    """Combine all pages into one string for preview / later chunking."""
    parts = [doc.page_content.strip() for doc in documents if doc.page_content.strip()]
    return "\n\n".join(parts)
