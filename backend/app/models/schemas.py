"""
Pydantic models = typed "contracts" for API request/response bodies.

Why use them?
- FastAPI auto-validates data
- Auto-generates OpenAPI docs at /docs
- Clear structure for frontend TypeScript later
"""

from pydantic import BaseModel, Field


class UploadResponse(BaseModel):
    """Returned after a resume PDF is saved successfully."""

    resume_id: str = Field(..., description="Unique ID for this uploaded resume")
    filename: str = Field(..., description="Original filename from the user")
    size_bytes: int = Field(..., description="File size in bytes")
    message: str = Field(default="Resume uploaded successfully")


class ExtractResponse(BaseModel):
    """Returned after PDF text is extracted."""

    resume_id: str
    page_count: int = Field(..., description="Number of PDF pages processed")
    character_count: int = Field(..., description="Total characters in extracted text")
    text_preview: str = Field(
        ...,
        description="First ~500 characters (full text saved on server for later phases)",
    )
    cached_text_path: str = Field(
        ...,
        description="Relative path to saved .txt file on the server",
    )
    message: str = Field(default="Text extracted successfully")


class ChunkPreview(BaseModel):
    """One chunk sample returned to the UI."""

    index: int
    char_count: int
    preview: str = Field(..., description="First ~200 characters of this chunk")
    metadata: dict = Field(default_factory=dict)


class ChunkResponse(BaseModel):
    """Returned after resume text is split into chunks."""

    resume_id: str
    chunk_count: int
    chunk_size: int = Field(..., description="Target max characters per chunk")
    chunk_overlap: int = Field(..., description="Shared characters between consecutive chunks")
    total_characters: int = Field(..., description="Sum of all chunk lengths (overlap counted per chunk)")
    sample_chunks: list[ChunkPreview] = Field(
        ...,
        description="First few chunks so you can inspect quality in the UI",
    )
    cached_chunks_path: str
    message: str = Field(default="Chunking complete")


class EmbedResponse(BaseModel):
    """Returned after chunks are converted to embedding vectors."""

    resume_id: str
    model_name: str = Field(..., description="HuggingFace model used")
    embedding_dimension: int = Field(
        ...,
        description="Length of each vector (e.g. 384 for MiniLM-L6-v2)",
    )
    chunk_count: int
    sample_vector_preview: list[float] = Field(
        ...,
        description="First 8 numbers of chunk 0's vector (proof embeddings exist)",
    )
    cached_embeddings_path: str
    cached_meta_path: str
    message: str = Field(default="Embeddings generated successfully")


class IndexResponse(BaseModel):
    """Returned after chunks are stored in ChromaDB."""

    resume_id: str
    collection_name: str
    document_count: int
    chroma_persist_dir: str
    used_precomputed_embeddings: bool = Field(
        ...,
        description="True if Phase 5 .npy vectors were reused",
    )
    message: str = Field(default="Indexed in ChromaDB")


class IndexStatusResponse(BaseModel):
    resume_id: str
    indexed: bool
    document_count: int
    collection_name: str | None = None
    chroma_persist_dir: str | None = None
    used_precomputed_embeddings: bool | None = None


class RetrieveRequest(BaseModel):
    """Body for similarity search."""

    query: str = Field(..., min_length=1, description="Natural language question about the resume")
    top_k: int | None = Field(
        default=None,
        ge=1,
        le=10,
        description="How many chunks to return (default from server settings)",
    )


class RetrievedChunk(BaseModel):
    rank: int
    chunk_index: int | None = None
    content: str
    score: float = Field(
        ...,
        description="Distance score from Chroma — lower usually means more similar",
    )
    metadata: dict = Field(default_factory=dict)


class RetrieveResponse(BaseModel):
    resume_id: str
    query: str
    top_k: int
    results: list[RetrievedChunk]
    message: str = Field(
        default="Retrieved chunks will be sent to the LLM in Phase 9 (RAG)."
    )


class LLMStatusResponse(BaseModel):
    configured: bool
    model: str
    message: str


class LLMTestRequest(BaseModel):
    message: str = Field(..., min_length=1, description="Prompt sent to Gemini")


class LLMTestResponse(BaseModel):
    reply: str
    model: str
    message: str = Field(default="Direct LLM call (no resume context yet — Phase 9 adds RAG)")


class ChatRequest(BaseModel):
    question: str = Field(..., min_length=1, description="Question about the uploaded resume")
    top_k: int | None = Field(default=None, ge=1, le=10)


class ChatSourceChunk(BaseModel):
    rank: int
    chunk_index: int | None = None
    content: str
    score: float


class ChatResponse(BaseModel):
    resume_id: str
    question: str
    answer: str
    model: str
    sources: list[ChatSourceChunk] = Field(
        ...,
        description="Resume chunks retrieved and used as context",
    )
    message: str = Field(default="RAG answer generated from your resume")


class ProjectItem(BaseModel):
    name: str
    description: str = ""


class ResumeAnalysisResponse(BaseModel):
    resume_id: str
    model: str
    ats_score: int = Field(..., ge=0, le=100, description="Estimated ATS compatibility 0-100")
    ats_feedback: list[str] = Field(default_factory=list)
    skills: list[str] = Field(default_factory=list)
    projects: list[ProjectItem] = Field(default_factory=list)
    experience_summary: str
    cached: bool = Field(default=False, description="True if returned from prior analysis file")
    message: str = Field(default="Resume analysis complete")
