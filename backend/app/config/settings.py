"""
Central configuration loaded from environment variables.

Why pydantic-settings?
- Validates types automatically (e.g. port must be int)
- Reads from `.env` so secrets never go in source code
- One place to change API URLs, model names, CORS origins later
"""

from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

# Always load backend/.env even if uvicorn is started from another folder
_BACKEND_DIR = Path(__file__).resolve().parent.parent.parent
_ENV_FILE = _BACKEND_DIR / ".env"


class Settings(BaseSettings):
    """Application settings with sensible defaults for local development."""

    model_config = SettingsConfigDict(
        env_file=str(_ENV_FILE),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "Resume Analyzer API"
    api_prefix: str = "/api"
    environment: str = "development"  # development | production
    debug: bool = True

    # Comma-separated origins, e.g. http://localhost:5173,https://your-app.vercel.app
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"
    # Optional regex for Vercel previews: https://.*\.vercel\.app
    cors_origin_regex: str = ""

    # Where uploaded PDFs are stored (relative to backend/ when running uvicorn)
    upload_dir: str = "uploads"
    max_upload_size_mb: int = 5

    # Chunking (characters). Phase 5 embeddings use these chunks.
    # Overlap = shared text between neighbors so sentences split at boundaries aren't lost.
    chunk_size: int = 1000
    chunk_overlap: int = 200

    # huggingface = local MiniLM (dev) | gemini = API embeddings (Render production)
    embedding_provider: str = "huggingface"
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    embedding_device: str = "cpu"
    gemini_embedding_model: str = "models/text-embedding-004"

    # ChromaDB persistent storage (relative to backend/)
    chroma_persist_dir: str = "chroma_data"

    # How many chunks to retrieve per question (RAG context size tradeoff)
    retrieval_top_k: int = 4

    # Google Gemini (Phase 8+) — https://aistudio.google.com/apikey
    google_api_key: str = ""
    # Valid IDs change over time — see https://ai.google.dev/gemini-api/docs/models
    # flash-lite: best balance for free tier + availability (NOT gemini-1.5-flash — 404 on v1beta)
    gemini_model: str = "gemini-2.0-flash-lite"
    gemini_temperature: float = 0.3

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


settings = Settings()
