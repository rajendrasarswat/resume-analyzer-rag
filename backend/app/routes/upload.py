"""
Resume PDF upload endpoint.

HTTP method: POST (sending data to create/store something)
Content-Type: multipart/form-data (required for file uploads in browsers)
"""

from fastapi import APIRouter, File, HTTPException, UploadFile

from app.config.settings import settings
from app.models.schemas import UploadResponse
from app.services.upload_service import save_resume_pdf
from app.utils.file_validation import read_file_with_size_limit, validate_pdf_upload

router = APIRouter(tags=["Upload"])

MAX_SIZE_BYTES = settings.max_upload_size_mb * 1024 * 1024


@router.post("/upload", response_model=UploadResponse)
async def upload_resume(
    file: UploadFile = File(..., description="Resume PDF file"),
) -> UploadResponse:
    """
    Accept a PDF resume, validate it, save to `uploads/`, return a resume_id.

    The resume_id is used in later phases to:
    - parse text (Phase 3)
    - build vector index (Phase 6)
    - chat with that resume (Phase 9)
    """
    validate_pdf_upload(file, MAX_SIZE_BYTES)

    try:
        content = await read_file_with_size_limit(file, MAX_SIZE_BYTES)
    finally:
        # Release resources tied to the temp upload stream
        await file.close()

    if len(content) == 0:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")

    resume_id, _path, size_bytes = save_resume_pdf(content, file.filename or "resume.pdf")

    return UploadResponse(
        resume_id=resume_id,
        filename=file.filename or "resume.pdf",
        size_bytes=size_bytes,
        message="Resume uploaded successfully. Parsing starts in Phase 3.",
    )
