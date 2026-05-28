"""
Prompt templates for RAG (Retrieval-Augmented Generation).

The prompt injects retrieved resume chunks as "context" so the LLM
answers from YOUR resume instead of inventing facts.
"""

RAG_SYSTEM_INSTRUCTIONS = """You are an expert resume analyst and career coach.

Rules:
1. Answer ONLY using the RESUME CONTEXT below.
2. If the answer is not in the context, say: "I don't see that information in your resume."
3. Do not invent skills, companies, or dates.
4. Be clear and concise. Use bullet points for lists.
5. When assessing job fit (e.g. ML Engineer), explain briefly based on evidence in the resume.
"""

RAG_USER_TEMPLATE = """{instructions}

--- RESUME CONTEXT ---
{context}

--- USER QUESTION ---
{question}

--- YOUR ANSWER ---"""


def build_rag_prompt(context: str, question: str) -> str:
    """Combine instructions + retrieved chunks + user question into one prompt."""
    return RAG_USER_TEMPLATE.format(
        instructions=RAG_SYSTEM_INSTRUCTIONS,
        context=context.strip(),
        question=question.strip(),
    )


def format_chunks_as_context(chunks: list[dict]) -> str:
    """Turn retrieved chunks into a single context block for the LLM."""
    if not chunks:
        return "(No context retrieved.)"

    parts: list[str] = []
    for chunk in chunks:
        idx = chunk.get("chunk_index", chunk.get("rank", "?"))
        parts.append(f"[Section chunk {idx}]\n{chunk['content']}")
    return "\n\n".join(parts)


ANALYSIS_PROMPT = """You are an expert resume reviewer and ATS (Applicant Tracking System) specialist.

Analyze the resume text below. Return ONLY valid JSON (no markdown, no code fences).

Schema:
{{
  "ats_score": <integer 0-100, how well this resume would pass ATS + human scan>,
  "ats_feedback": [<3-5 short strings with actionable improvements>],
  "skills": [<technical and soft skills found, as strings>],
  "projects": [
    {{"name": "<project title>", "description": "<one line what they did/used>"}}
  ],
  "experience_summary": "<2-4 sentences summarizing work experience>"
}}

Rules:
- Base everything ONLY on the resume text provided.
- If a section is missing, use empty array or say so in experience_summary.
- ats_score considers: keywords, structure, clarity, measurable achievements, contact info presence.

--- RESUME TEXT ---
{resume_text}
"""
