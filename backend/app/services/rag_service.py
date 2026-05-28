"""
Full RAG pipeline: Retrieve → Augment prompt → Generate (with Gemini).

This is the core of the Resume Chatbot.
"""

from app.rag.prompts import build_rag_prompt, format_chunks_as_context
from app.services.llm_service import generate_reply
from app.services.retrieval_service import retrieve_chunks


async def chat_with_resume(
    resume_id: str,
    question: str,
    top_k: int | None = None,
) -> tuple[str, str, list[dict]]:
    """
    Run complete RAG for one user question.

    Returns:
        answer text, model name, list of source chunks used
    """
    # 1) RETRIEVE — similarity search in Chroma
    sources = retrieve_chunks(resume_id, question, top_k=top_k)

    # 2) AUGMENT — build prompt with context + question
    context = format_chunks_as_context(sources)
    prompt = build_rag_prompt(context, question)

    # 3) GENERATE — Gemini produces grounded answer
    answer, model_name = await generate_reply(prompt)

    return answer, model_name, sources
