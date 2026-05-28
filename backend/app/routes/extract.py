"""
Extract plain text from an uploaded resume PDF.

POST /api/resume/{resume_id}/extract
"""

from fastapi import APIRouter

from app.config.settings import settings
from app.models.schemas import ExtractResponse
from app.services.pdf_service import extract_resume_text

router = APIRouter(tags=["Extract"])

PREVIEW_LENGTH = 500


@router.post("/resume/{resume_id}/extract", response_model=ExtractResponse)
async def extract_text(resume_id: str) -> ExtractResponse:
    """
    Read PDF from disk → extract text → cache as .txt → return preview.

    `async` here is fine even though PDF read is sync; FastAPI runs it in a thread pool
    when needed. Extraction is fast for small resumes.
    """
    documents, full_text, txt_path = extract_resume_text(resume_id)

    preview = full_text[:PREVIEW_LENGTH]
    if len(full_text) > PREVIEW_LENGTH:
        preview += "..."

    return ExtractResponse(
        resume_id=resume_id,
        page_count=len(documents),
        character_count=len(full_text),
        text_preview=preview,
        cached_text_path=f"{settings.upload_dir}/{resume_id}.txt",
        message="Text extracted. Chunking happens in Phase 4.",
    )
