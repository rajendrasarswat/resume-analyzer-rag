"""
Health check route — proves the API is alive.

Used by:
- Browser / Postman during development
- Frontend "Check backend" button in Phase 1
- Deployment platforms (Render) for uptime checks later
"""

from fastapi import APIRouter

router = APIRouter(tags=["Health"])


@router.get("/health")
async def health_check() -> dict:
    """
  `async def` lets FastAPI handle many requests efficiently.
  For a simple JSON response we could use sync too; we keep async
  as the convention for all routes in this project.
  """
    return {
        "status": "ok",
        "message": "Resume Analyzer API is running",
        "phase": 1,
    }
