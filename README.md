# AI Resume Analyzer + RAG Chatbot

Beginner-friendly full-stack project: React + FastAPI + LangChain + Gemini + vector DB.

## Deployment (Phase 13)

See **[DEPLOYMENT.md](./DEPLOYMENT.md)** for full steps:

- **Backend** → [Render](https://render.com) (`backend/`, `render.yaml`, `build.sh`)
- **Frontend** → [Vercel](https://vercel.com) (`frontend/`, `vercel.json`)
- Set `VITE_API_URL` on Vercel → your Render URL
- Set `GOOGLE_API_KEY` + `CORS_ORIGINS` on Render

## Project layout

```text
resume-analyzer-rag/
├── backend/     # FastAPI API
└── frontend/    # React + Vite + Tailwind
```

## Phase 12 — Resume analysis

- **POST** `/api/resume/{resume_id}/analyze` — ATS score, skills, projects, summary
- Query `?refresh=true` to force re-run
- **GET** same URL returns cached analysis
- UI: **Analysis** tab (desktop: side panel; mobile: tab)

## Phase 10 — Chat UI

- Upload PDF in sidebar → auto pipeline (extract → chunk → embed → index)
- ChatGPT-style chat with typing animation + suggested questions
- Run: `cd frontend && npm run dev`

## Phase 9 — Full RAG chat

- **POST** `/api/resume/{resume_id}/chat`
- Body: `{"question": "What are my strongest skills?", "top_k": 4}`
- Pipeline: Chroma retrieve → prompt with context → Gemini answer
- Requires: indexed resume + `GOOGLE_API_KEY`

Example questions:
- What are my strongest skills?
- Summarize my experience
- What backend technologies do I know?
- Am I suitable for an ML Engineer role?

## Phase 8 — Gemini LLM

1. Get API key: https://aistudio.google.com/apikey  
2. Add to `backend/.env`:
   ```
   GOOGLE_API_KEY=your_key_here
   GEMINI_MODEL=gemini-2.0-flash
   ```
3. `pip install langchain-google-genai google-generativeai`
4. **GET** `/api/llm/status` — key configured?  
5. **POST** `/api/llm/test` — body: `{"message": "Hello!"}`

## Phase 7 — Retrieval (similarity search)

- **POST** `/api/resume/{resume_id}/retrieve`
- Body: `{"query": "What are my strongest skills?", "top_k": 4}`
- Returns ranked chunks (lower score ≈ more similar in Chroma)

## Phase 6 — ChromaDB vector store

```powershell
pip install chromadb langchain-chroma
```

- **POST** `/api/resume/{resume_id}/index` — store chunks in Chroma (chunk first; embed recommended)
- **GET** `/api/resume/{resume_id}/index` — check index status
- Data folder: `backend/chroma_data/`

## Phase 5 — Embeddings (HuggingFace)

```powershell
pip install numpy sentence-transformers torch
```

- **POST** `/api/resume/{resume_id}/embed` (chunk first)
- Model: `sentence-transformers/all-MiniLM-L6-v2` (384 dimensions)
- Output: `uploads/{id}_embeddings.npy` + `{id}_embeddings_meta.json`
- **First run**: downloads model (~1–3 min)

## Phase 4 — Chunking

```powershell
pip install langchain-text-splitters
```

- **POST** `/api/resume/{resume_id}/chunk` (run extract first)
- Config: `CHUNK_SIZE=1000`, `CHUNK_OVERLAP=200` in `.env`
- Cache: `uploads/{resume_id}_chunks.json`

## Phase 3 — PDF text extraction

```powershell
cd backend
.venv\Scripts\Activate.ps1
pip install langchain-core langchain-community pypdf
uvicorn app.main:app --reload --port 8000
```

- **POST** `http://127.0.0.1:8000/api/resume/{resume_id}/extract`
- Saves full text to `backend/uploads/{resume_id}.txt`
- UI: upload → click **Extract text from PDF**

## Phase 2 — PDF upload

- **POST** `http://127.0.0.1:8000/api/upload` — multipart form field name: `file`
- Saved to `backend/uploads/{resume_id}.pdf`
- Try in Swagger: http://127.0.0.1:8000/docs → **Upload** → **POST /api/upload**

## Phase 1 — Run locally

### Terminal 1 — Backend

```powershell
cd resume-analyzer-rag\backend
.venv\Scripts\Activate.ps1
uvicorn app.main:app --reload --port 8000
```

Test: http://127.0.0.1:8000/api/health

### Terminal 2 — Frontend

```powershell
cd resume-analyzer-rag\frontend
npm install
npm run dev
```

Open the Vite URL, click **Check backend connection**. You should see JSON with `"status": "ok"`.

## Postman (optional)

- Method: `GET`
- URL: `http://127.0.0.1:8000/api/health`
