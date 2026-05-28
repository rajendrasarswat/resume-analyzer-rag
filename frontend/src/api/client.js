/**
 * Single place for all backend HTTP calls.
 *
 * VITE_API_URL comes from `.env` (Vite only exposes vars prefixed with VITE_).
 * Default matches local FastAPI during development.
 */

const API_BASE_URL =
  import.meta.env.VITE_API_URL?.replace(/\/$/, "") || "http://127.0.0.1:8000";

/**
 * @param {string} path - e.g. "/api/health"
 * @param {RequestInit} [options]
 */
export async function apiFetch(path, options = {}) {
  const url = `${API_BASE_URL}${path.startsWith("/") ? path : `/${path}`}`;

  const isFormData = options.body instanceof FormData;
  const headers = { ...options.headers };

  // JSON APIs need Content-Type; multipart file uploads must NOT set it
  // (browser adds boundary automatically).
  if (!isFormData && !headers["Content-Type"]) {
    headers["Content-Type"] = "application/json";
  }

  const response = await fetch(url, {
    ...options,
    headers,
  });

  if (!response.ok) {
    const text = await response.text();
    throw new Error(text || `Request failed: ${response.status}`);
  }

  return response.json();
}

/** Phase 1: verify backend is reachable from the browser. */
export function checkHealth() {
  return apiFetch("/api/health");
}

/**
 * Phase 2: upload resume PDF as multipart/form-data.
 * @param {File} file - from <input type="file" accept=".pdf" />
 */
export function uploadResume(file) {
  const formData = new FormData();
  formData.append("file", file);

  return apiFetch("/api/upload", {
    method: "POST",
    body: formData,
  });
}

/** Phase 3: extract text from an uploaded resume by resume_id */
export function extractResumeText(resumeId) {
  return apiFetch(`/api/resume/${resumeId}/extract`, {
    method: "POST",
  });
}

/** Phase 4: split extracted text into overlapping chunks */
export function chunkResume(resumeId) {
  return apiFetch(`/api/resume/${resumeId}/chunk`, {
    method: "POST",
  });
}

/** Phase 5: generate HuggingFace embeddings (may take 1–3 min first time) */
export function embedResume(resumeId) {
  return apiFetch(`/api/resume/${resumeId}/embed`, {
    method: "POST",
  });
}

/** Phase 6: store vectors in ChromaDB */
export function indexResume(resumeId) {
  return apiFetch(`/api/resume/${resumeId}/index`, {
    method: "POST",
  });
}

export function getIndexStatus(resumeId) {
  return apiFetch(`/api/resume/${resumeId}/index`);
}

/** Phase 7: similarity search — retrieve relevant chunks for a question */
export function retrieveChunks(resumeId, query, topK = 4) {
  return apiFetch(`/api/resume/${resumeId}/retrieve`, {
    method: "POST",
    body: JSON.stringify({ query, top_k: topK }),
  });
}

/** Phase 8: test Gemini (no resume context) */
export function getLlmStatus() {
  return apiFetch("/api/llm/status");
}

export function testLlm(message) {
  return apiFetch("/api/llm/test", {
    method: "POST",
    body: JSON.stringify({ message }),
  });
}

/** Phase 9: full RAG — retrieve + Gemini answer grounded in resume */
export function chatWithResume(resumeId, question, topK = 4) {
  return apiFetch(`/api/resume/${resumeId}/chat`, {
    method: "POST",
    body: JSON.stringify({ question, top_k: topK }),
  });
}

/** Phase 12: ATS score, skills, projects, experience summary */
export function analyzeResume(resumeId, refresh = false) {
  const q = refresh ? "?refresh=true" : "";
  return apiFetch(`/api/resume/${resumeId}/analyze${q}`, {
    method: "POST",
  });
}

export function getResumeAnalysis(resumeId) {
  return apiFetch(`/api/resume/${resumeId}/analyze`);
}

export { API_BASE_URL };
