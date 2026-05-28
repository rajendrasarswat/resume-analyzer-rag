"""
Call Gemini for text generation (Phase 8 — no RAG yet).
"""

from fastapi import HTTPException
from langchain_core.messages import HumanMessage

from app.config.settings import settings
from app.rag.llm import FALLBACK_GEMINI_MODELS, get_llm


def is_llm_configured() -> bool:
    return bool(settings.google_api_key and settings.google_api_key.strip())


def _extract_reply_content(content) -> str:
    if isinstance(content, list):
        return "".join(
            part.get("text", str(part)) if isinstance(part, dict) else str(part)
            for part in content
        )
    return str(content)


async def generate_reply(user_message: str) -> tuple[str, str]:
    """
    Send a single user message to Gemini and return (reply_text, model_name).

    Tries fallback models if the configured model returns 404 NOT_FOUND.
    """
    if not is_llm_configured():
        raise HTTPException(
            status_code=503,
            detail=(
                "Gemini API key not configured. Set GOOGLE_API_KEY in backend/.env "
                "(get one at https://aistudio.google.com/apikey)"
            ),
        )

    message = user_message.strip()
    if not message:
        raise HTTPException(status_code=400, detail="Message cannot be empty.")

    models_to_try: list[str] = []
    for name in (settings.gemini_model, *FALLBACK_GEMINI_MODELS):
        if name not in models_to_try:
            models_to_try.append(name)

    last_error: Exception | None = None

    for model_name in models_to_try:
        try:
            llm = get_llm(model_name)
            response = await llm.ainvoke([HumanMessage(content=message)])
            return _extract_reply_content(response.content), model_name
        except ValueError as exc:
            raise HTTPException(status_code=503, detail=str(exc)) from exc
        except Exception as exc:
            err_text = str(exc).lower()
            last_error = exc

            if "not_found" in err_text or "404" in err_text:
                continue  # try next model

            if "api key" in err_text or "api_key_invalid" in err_text or "expired" in err_text:
                raise HTTPException(
                    status_code=401,
                    detail=(
                        "Gemini API key is invalid or expired. Create a new key at "
                        "https://aistudio.google.com/apikey"
                    ),
                ) from exc

            if "resource_exhausted" in err_text or "429" in err_text or "quota" in err_text:
                raise HTTPException(
                    status_code=429,
                    detail=(
                        f"Gemini quota exceeded for model '{model_name}'. Wait ~1 minute, or set "
                        "GEMINI_MODEL=gemini-2.0-flash-lite in backend/.env. "
                        "Usage: https://ai.dev/rate-limit"
                    ),
                ) from exc

            raise HTTPException(
                status_code=502,
                detail=f"Gemini API error ({model_name}): {exc}",
            ) from exc

    raise HTTPException(
        status_code=404,
        detail=(
            f"No working Gemini model found. Tried: {', '.join(models_to_try)}. "
            "Set GEMINI_MODEL=gemini-2.0-flash-lite in backend/.env and restart. "
            "See https://ai.google.dev/gemini-api/docs/models"
        ),
    ) from last_error
