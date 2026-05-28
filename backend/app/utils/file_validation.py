"""
Validate uploaded files before saving to disk.

Security note (production): never trust only the file extension;
in later phases we also validate PDF content when parsing.
"""

from fastapi import HTTPException, UploadFile

ALLOWED_CONTENT_TYPES = {
    "application/pdf",
    "application/x-pdf",
}


def validate_pdf_upload(file: UploadFile, max_size_bytes: int) -> None:
    """
    Raise HTTPException if the file is not an acceptable PDF upload.
    Called before reading the full file into memory when possible.
    """
    if not file.filename:
        raise HTTPException(status_code=400, detail="No filename provided.")

    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed. Please upload a .pdf resume.",
        )

    # Browsers send content_type; curl/Postman may omit it — we allow missing type
    # if extension is .pdf (Phase 3 will validate actual PDF bytes).
    if file.content_type and file.content_type not in ALLOWED_CONTENT_TYPES:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid file type: {file.content_type}. Expected PDF.",
        )


async def read_file_with_size_limit(file: UploadFile, max_size_bytes: int) -> bytes:
    """
    Read upload in chunks so we can reject oversized files early.
    """
    chunks: list[bytes] = []
    total = 0

    while True:
        chunk = await file.read(1024 * 1024)  # 1 MB at a time
        if not chunk:
            break
        total += len(chunk)
        if total > max_size_bytes:
            raise HTTPException(
                status_code=413,
                detail=f"File too large. Maximum size is {max_size_bytes // (1024 * 1024)} MB.",
            )
        chunks.append(chunk)

    return b"".join(chunks)
