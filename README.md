# KhasiGPT

A research-grounded Khasi knowledge assistant. The goal is to accept Khasi and English questions, retrieve evidence from a curated knowledge base, and answer in the requested language with traceable sources.

## First milestone
- FastAPI web application and API
- NVIDIA OpenAI-compatible API integration
- Nemotron 3 Ultra 550B-A55B default model
- Runtime model selector, initially including Nemotron 3.5 Super VL 120B
- Auto / Khasi / English / Khasi + English response modes
- Local Markdown + Khasi source-registry indexing with SQLite FTS5 keyword retrieval
- Source references attached to answers

**Khasi language quality is experimental.** Khasi is not in Nemotron 3 Ultra's published supported-language list. We need a test set reviewed by fluent Khasi speakers before claiming reliable Khasi fluency.

## Structure

```text
backend/app/main.py  FastAPI API
backend/requirements.txt
web/                  Website UI
scripts/ingest.py     Markdown indexer
knowledge_base/       Add research Markdown here
data/                 Local SQLite index (not committed)
.env.example
```

## Run locally

Requires Python 3.10+ and an NVIDIA API key from https://build.nvidia.com/.

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r backend/requirements.txt
```

Copy `.env.example` to `.env` and set `NVIDIA_API_KEY`. The Khasi language research snapshot is already included under `knowledge_base/language_reference/`. To refresh it from the separate private repository, set `KHASI_LANGUAGE_TOKEN` to a GitHub token with read access, then run `python scripts/sync_language_repo.py`.

```bash
python scripts/ingest.py
uvicorn backend.app.main:app --reload
```

Open http://127.0.0.1:8000.

## NVIDIA model configuration

Default: `nvidia/nemotron-3-ultra-550b-a55b`

Alternative initially configured: `nvidia/nemotron-3.5-super-vl-120b-a12b`

API base URL: `https://integrate.api.nvidia.com/v1`

Edit `AVAILABLE_MODELS` in `.env` to expose additional NVIDIA-compatible model IDs in the selector. The server only accepts configured models. Keep API keys on the server; never put them in browser code or Git.

## Current retrieval limitation

The current index uses SQLite FTS5 keyword search. The app builds the index on first knowledge request if it is missing; on Vercel it stores the generated SQLite database in writable `/tmp` storage. It indexes the mirrored Khasi research Markdown and turns each entry in `source_registry.json` into a searchable source-metadata document. This is a lightweight RAG baseline, not semantic or hybrid retrieval. It does not download third-party corpora or dictionary contents. New commits to `Khasi_Language` do not automatically appear here: sync the approved files and rerun ingestion. Multilingual embeddings, automated private-repository sync, PDF ingestion, streaming, and a populated native-speaker-reviewed Khasi evaluation set remain future work.

## API
- `GET /api/health`
- `GET /api/models`
- `GET /api/sources`
- `POST /api/chat`

## Research principles

Do not invent sources or cultural facts. Distinguish documented evidence, oral tradition, scholarly interpretation, contested claims, and uncertainty. Do not conflate Khasi, Pnar/Jaintia, War, Bhoi, or other communities and dialects. Respect source licensing, consent, privacy, and access restrictions.
