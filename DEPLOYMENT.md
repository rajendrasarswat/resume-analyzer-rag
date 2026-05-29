# Phase 13 — Deployment Guide

Deploy **frontend → Vercel** and **backend → Render**.

```text
User Browser
    → Vercel (React static site)
        → Render (FastAPI API)
            → Gemini API
            → HuggingFace embeddings (on server)
            → ChromaDB (on server disk)
```

---

## Before you deploy

1. Push the project to **GitHub** (do not commit `.env` files).
2. Have a **Gemini API key**: https://aistudio.google.com/apikey
3. Free tiers have limits:
   - **Render free**: 512 MB RAM — use `EMBEDDING_PROVIDER=gemini` (no PyTorch). Service sleeps when idle.
   - **Vercel free**: fine for the React app.
   - **Gemini free**: rate limits apply.

---

## Part A — Deploy backend (Render)

### Step 1: Create Web Service

1. Go to https://render.com and sign in with GitHub.
2. **New +** → **Web Service** → connect your repository.
3. Settings:

| Setting | Value |
|---------|--------|
| **Name** | `resume-analyzer-api` |
| **Root Directory** | `resume-analyzer-rag/backend` |
| **Runtime** | Python 3 |
| **Build Command** | `./build.sh` |
| **Start Command** | `uvicorn app.main:app --host 0.0.0.0 --port $PORT` |
| **Health Check Path** | `/api/health` |

4. **Plan**: Free (for learning).

### Step 2: Environment variables (Render → Environment)

| Key | Value |
|-----|--------|
| `GOOGLE_API_KEY` | your Gemini key |
| `GEMINI_MODEL` | `gemini-2.0-flash-lite` |
| `DEBUG` | `false` |
| `ENVIRONMENT` | `production` |
| `CORS_ORIGINS` | `https://YOUR-APP.vercel.app` (update after Vercel deploy) |
| `CORS_ORIGIN_REGEX` | `https://.*\.vercel\.app` |
| `EMBEDDING_PROVIDER` | `gemini` (required on 512MB free tier) |
| `GEMINI_EMBEDDING_MODEL` | `models/text-embedding-004` |

5. Click **Create Web Service**. First build takes **10–20 minutes** (PyTorch + models).

6. Copy your backend URL, e.g. `https://resume-analyzer-api.onrender.com`

### Step 3: Test backend

Open:

- `https://YOUR-RENDER-URL.onrender.com/api/health` → `{"status":"ok",...}`

### Render notes

- **Out of memory (512MB)**: The repo uses `requirements-render.txt` + `EMBEDDING_PROVIDER=gemini` so PyTorch is **not** installed on Render. If you still see OOM, upgrade to a 2GB plan or redeploy after pulling latest code.
- **Cold start**: free tier sleeps; first request after idle may take 30–60s.
- **Disk**: uploads/Chroma live on server disk — data can be lost on redeploy. OK for demos; production uses S3 + hosted vector DB.

**Blueprint option**: use `backend/render.yaml` → Render **New Blueprint**.

---

## Part B — Deploy frontend (Vercel)

### Step 1: Import project

1. Go to https://vercel.com and sign in with GitHub.
2. **Add New** → **Project** → import the same repo.
3. Settings:

| Setting | Value |
|---------|--------|
| **Framework Preset** | Vite |
| **Root Directory** | `resume-analyzer-rag/frontend` |
| **Build Command** | `npm run build` |
| **Output Directory** | `dist` |

### Step 2: Environment variable

| Key | Value |
|-----|--------|
| `VITE_API_URL` | `https://YOUR-RENDER-URL.onrender.com` (no trailing `/`) |

Apply to **Production**, **Preview**, and **Development**.

### Step 3: Deploy

Click **Deploy**. Copy your Vercel URL, e.g. `https://resume-analyzer-rag.vercel.app`

### Step 4: Update Render CORS

Back on Render, set:

```env
CORS_ORIGINS=https://resume-analyzer-rag.vercel.app
```

(Use your real Vercel URL.) `CORS_ORIGIN_REGEX` already allows preview URLs.

Redeploy or wait for env reload.

---

## Part C — End-to-end test (production)

1. Open your **Vercel** URL.
2. Upload a PDF — wait for pipeline ✓ (first time may be slow on Render).
3. **Chat** — ask a question.
4. **Analysis** — run analyze.

If CORS errors appear in browser DevTools → fix `CORS_ORIGINS` on Render.

---

## GitHub checklist

`.gitignore` should exclude:

- `backend/.env`
- `backend/.venv/`
- `backend/uploads/`
- `backend/chroma_data/`
- `frontend/.env`
- `frontend/node_modules/`

Never commit API keys.

---

## Custom domains (optional)

- **Vercel**: Project → Settings → Domains
- **Render**: Service → Settings → Custom Domain

Update `CORS_ORIGINS` with the custom frontend domain.

---

## Troubleshooting

| Problem | Fix |
|---------|-----|
| CORS error | Match Vercel URL in `CORS_ORIGINS` on Render |
| 502 / timeout on Render | Cold start — wait and retry; check logs |
| 429 Gemini | Quota — wait or change model |
| Build OOM on Render | Use `requirements-render.txt` build; set `EMBEDDING_PROVIDER=gemini` |
| Ran out of memory 512MB | Same — do not use local HuggingFace on free tier |
| `VITE_API_URL` wrong | Rebuild Vercel after changing env var |

---

## What’s next (Phase 14)

Production hardening: rate limiting, Redis cache, S3 uploads, Pinecone/pgvector, job queues, auth.
