"""
PDF text extraction service.

Flow:
  resume_id → find PDF on disk → PyPDFLoader → Documents → plain text + cache file
"""

from pathlib import Path

from fastapi import HTTPException
from langchain_core.documents import Document

from app.config.settings import settings
from app.rag.pdf_loader import load_pdf_as_documents, merge_documents_text
from app.services.upload_service import get_resume_pdf_path


def get_parsed_text_path(resume_id: str) -> Path:
    """Cached extracted text: uploads/{resume_id}.txt"""
    return Path(settings.upload_dir) / f"{resume_id}.txt"


def extract_resume_text(resume_id: str) -> tuple[list[Document], str, Path]:
    """
    Extract text from uploaded PDF and save a .txt cache.

    Returns:
        documents, full_text, cached_txt_path
    """
    pdf_path = get_resume_pdf_path(resume_id)
    if not pdf_path.exists():
        raise HTTPException(
            status_code=404,
            detail=f"Resume not found for id: {resume_id}. Upload a PDF first.",
        )

    try:
        documents = load_pdf_as_documents(pdf_path)
    except Exception as exc:
        raise HTTPException(
            status_code=422,
            detail=f"Could not read PDF. It may be corrupted or image-only (scanned): {exc}",
        ) from exc

    full_text = merge_documents_text(documents)
    if not full_text.strip():
        raise HTTPException(
            status_code=422,
            detail=(
                "No text found in PDF. Scanned/image resumes need OCR (not in this beginner phase)."
            ),
        )

    txt_path = get_parsed_text_path(resume_id)
    txt_path.write_text(full_text, encoding="utf-8")

    return documents, full_text, txt_path
