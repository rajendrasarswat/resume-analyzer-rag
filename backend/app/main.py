"""
FastAPI application entry point.

Run locally:
  uvicorn app.main:app --reload --port 8000

Then open:
  - http://127.0.0.1:8000/docs  (interactive API docs)
  - http://127.0.0.1:8000/api/health
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config.settings import settings
from app.routes import analysis, chat, chunk, embed, extract, health, index_route, llm, retrieve, upload

app = FastAPI(
    title=settings.app_name,
    description="AI Resume Analyzer + RAG Chatbot — backend API",
    version="0.1.0",
    debug=settings.debug,
)

# CORS = Cross-Origin Resource Sharing
# Browser security: frontend (port 5173) cannot call backend (port 8000)
# unless the backend explicitly allows that origin.
_cors_kwargs: dict = {
    "allow_origins": settings.cors_origin_list,
    "allow_credentials": True,
    "allow_methods": ["*"],
    "allow_headers": ["*"],
}
if settings.cors_origin_regex.strip():
    _cors_kwargs["allow_origin_regex"] = settings.cors_origin_regex.strip()

app.add_middleware(CORSMiddleware, **_cors_kwargs)

# Mount health routes under /api → full path: /api/health
app.include_router(health.router, prefix=settings.api_prefix)
app.include_router(upload.router, prefix=settings.api_prefix)
app.include_router(extract.router, prefix=settings.api_prefix)
app.include_router(chunk.router, prefix=settings.api_prefix)
app.include_router(embed.router, prefix=settings.api_prefix)
app.include_router(index_route.router, prefix=settings.api_prefix)
app.include_router(retrieve.router, prefix=settings.api_prefix)
app.include_router(llm.router, prefix=settings.api_prefix)
app.include_router(chat.router, prefix=settings.api_prefix)
app.include_router(analysis.router, prefix=settings.api_prefix)


@app.get("/")
async def root() -> dict:
    """Friendly root so visiting :8000 in the browser is not a 404."""
    return {
        "message": "Resume Analyzer API",
        "docs": "/docs",
        "health": f"{settings.api_prefix}/health",
    }
