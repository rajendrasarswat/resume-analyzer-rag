"""
Business logic for saving uploaded resume PDFs.

`routes/` = HTTP layer (status codes, request parsing)
`services/` = what to do with the data (save file, later: parse, embed)
"""

import uuid
from pathlib import Path

from app.config.settings import settings


def ensure_upload_dir() -> Path:
    """Create uploads folder if it does not exist."""
    upload_dir = Path(settings.upload_dir)
    upload_dir.mkdir(parents=True, exist_ok=True)
    return upload_dir


def get_resume_pdf_path(resume_id: str) -> Path:
    """Path to uploaded PDF: uploads/{resume_id}.pdf"""
    return ensure_upload_dir() / f"{resume_id}.pdf"


def save_resume_pdf(content: bytes, original_filename: str) -> tuple[str, Path, int]:
    """
    Save PDF bytes to disk with a unique resume_id.

    Returns:
        resume_id, saved_path, size_bytes
    """
    resume_id = str(uuid.uuid4())
    upload_dir = ensure_upload_dir()
    saved_path = upload_dir / f"{resume_id}.pdf"

    saved_path.write_bytes(content)

    return resume_id, saved_path, len(content)
