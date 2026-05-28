"""
Google Gemini LLM via LangChain.

Model IDs change — see https://ai.google.dev/gemini-api/docs/models
"""

from langchain_google_genai import ChatGoogleGenerativeAI

from app.config.settings import settings

# Fallbacks if primary model returns 404 NOT_FOUND on your API key/region
FALLBACK_GEMINI_MODELS = (
    "gemini-2.0-flash-lite",
    "gemini-2.0-flash",
    "gemini-1.5-flash-002",
)


def get_llm(model: str | None = None) -> ChatGoogleGenerativeAI:
    """
    Create a Gemini chat model instance.

    Requires GOOGLE_API_KEY in backend/.env
    Get a free key: https://aistudio.google.com/apikey
    """
    if not settings.google_api_key:
        raise ValueError(
            "GOOGLE_API_KEY is not set. Add it to backend/.env and restart the server."
        )

    return ChatGoogleGenerativeAI(
        model=model or settings.gemini_model,
        google_api_key=settings.google_api_key,
        temperature=settings.gemini_temperature,
    )
