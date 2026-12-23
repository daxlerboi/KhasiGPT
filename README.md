---
title: KhasiGPT
emoji: 🌿
colorFrom: green
colorTo: blue
sdk: gradio
app_file: app.py
short_description: A research-grounded Khasi and English knowledge assistant.
---

# KhasiGPT

A research-grounded Khasi knowledge assistant. Ask questions in Khasi or English and explore language, history, culture and research.

This Hugging Face Space uses a Gradio interface around the existing FastAPI backend in `backend/app/main.py`. The retrieval, language detection, prompt construction, NVIDIA inference, and optional live research logic remain in the existing backend. The Gradio interface is a lightweight alternative deployment; it does not replace the existing Vercel application.

## Features

- Khasi and English chat with Auto / Khasi / English / Khasi + English response modes
- Select among the model IDs configured through `AVAILABLE_MODELS`
- SQLite FTS5 retrieval over the curated Khasi knowledge collection
- Periodic request-time sync of public Khasi language and culture research repositories
- Live web search for prompts detected as Khasi
- Evidence-aware responses with source references

**Khasi language quality is experimental.** Do not treat generated Khasi as verified without fluent-speaker review. Nemotron model language coverage and Khasi performance must be evaluated before making fluency claims.

## Deploy on Hugging Face Spaces

1. Create a new Space and choose **Gradio** as the SDK.
2. Add the files from this repository to the Space repository, including `app.py`, `backend/`, `scripts/`, and `knowledge_base/`.
3. In Space Settings → Variables and secrets, add the secret `NVIDIA_API_KEY`.
4. Restart the Space and check its build/runtime logs.

The Space runs `app.py` on port 7860. Never commit API keys or put them in browser-side code.

Optional configuration:
- `DEFAULT_MODEL`: NVIDIA model ID used by default.
- `AVAILABLE_MODELS`: comma-separated model IDs exposed in the model selector.
- `NVIDIA_BASE_URL`: defaults to `https://integrate.api.nvidia.com/v1`.
- `KHASI_LANGUAGE_TOKEN`: optional GitHub token if the language repository needs authenticated read access.
- `KHASIGPT_DB`: SQLite database path. For persistence, attach persistent storage if available and point this variable at its mounted path.

## Existing project

- Existing FastAPI backend: `backend/app/main.py`
- Gradio Space entry point: `app.py`
- Existing browser application: `web/`
- Knowledge indexer: `scripts/ingest.py`
- Curated knowledge: `knowledge_base/`

The original Vercel deployment and browser application remain separate and are not changed by this Gradio entry point.

## Retrieval and persistence notes

The current retrieval engine uses SQLite FTS5 keyword search, not vector/semantic search. The backend attempts to sync approved text files from the public `daxlerboi/Khasi_Language` and `daxlerboi/Khasi_Culture_Research` repositories when a knowledge request arrives. This is request-time refresh logic, not a guaranteed background scheduler. Hugging Face Space local disk may be reset when the Space restarts; generated database/index files should not be assumed persistent unless persistent storage is configured.

## API and backend

The original FastAPI backend provides `GET /api/health`, `GET /api/models`, `GET /api/sources`, and `POST /api/chat` for deployments that run the API directly.

## Research principles

Do not invent sources or cultural facts. Distinguish documented evidence, oral tradition, scholarly interpretation, contested claims, and uncertainty. Do not conflate Khasi, Pnar/Jaintia, War, Bhoi, or other communities and dialects. Respect source licensing, consent, privacy, and access restrictions.
