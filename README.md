---
title: KhasiGPT
emoji: 🌿
colorFrom: green
colorTo: blue
sdk: docker
app_port: 7860
short_description: A research-grounded Khasi and English knowledge assistant.
---

# KhasiGPT

A research-grounded Khasi knowledge assistant. The goal is to accept Khasi and English questions, retrieve evidence from a curated knowledge base, and answer in the requested language with traceable sources.

## First milestone
- FastAPI web application and API
- NVIDIA OpenAI-compatible API integration
- Nemotron 3 Ultra 550B-A55B default model
- Runtime model selector, initially including Nemotron 3.5 Super VL 120B
- Auto / Khasi / English / Khasi + English response modes
- Periodic public-repository sync for Khasi language and culture research, indexed with SQLite FTS5
- Live web search for prompts detected as Khasi, with separate repository and web citations
- Model-first answer generation: retrieved material grounds the model rather than replacing its reasoning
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
Dockerfile            Hugging Face Spaces deployment
```

## Run locally

Requires Python 3.10+ and an NVIDIA API key from https://build.nvidia.com/.

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r backend/requirements.txt
```

Copy `.env.example` to `.env` and set `NVIDIA_API_KEY`. The Khasi language research snapshot is already included under `knowledge_base/language_reference/`. To refresh it from the separate private repository, set `KHASI_LANGUAGE_TOKEN` to a GitHub token with read access, then run `python scripts/sync_language_repo.py`.

```bash
python scripts/ingest.py
uvicorn backend.app.main:app --reload
```

Open http://127.0.0.1:8000.

## Deploy on Hugging Face Spaces

This repository is configured as a Docker Space. Create a new Space, select **Docker** as the SDK, and use this repository as its source (or push this repository to the Space's Git remote).

In the Space settings, add the following runtime secret:

- `NVIDIA_API_KEY`: your NVIDIA API key.

Optional secrets/variables:

- `KHASI_LANGUAGE_TOKEN`: only if the language repository requires authenticated read access.
- `GITHUB_MCP_TOKEN`: only if the optional GitHub MCP integration is enabled.
- `GITHUB_MCP_URL`: defaults to `https://api.githubcopilot.com/mcp/`.

The container listens on port `7860`. The SQLite index and mirrored repository files are runtime-generated. Hugging Face container disk is ephemeral across restarts unless persistent storage is enabled. To retain the SQLite index, attach persistent storage and set the Space variable `KHASIGPT_DB=/data/khasi_gpt.db`. Do not add API keys to this repository or to frontend code.

The Space will rebuild when you push changes. Check its build and runtime logs if startup fails.

## NVIDIA model configuration

Default: `nvidia/nemotron-3-ultra-550b-a55b`

Alternative initially configured: `nvidia/nemotron-3.5-super-vl-120b-a12b`

API base URL: `https://integrate.api.nvidia.com/v1`

Edit `AVAILABLE_MODELS` in `.env` to expose additional NVIDIA-compatible model IDs in the selector. The server only accepts configured models. Keep API keys on the server; never put them in browser code or Git.

## GitHub MCP integration

KhasiGPT can optionally connect to GitHub's official remote MCP server at `https://api.githubcopilot.com/mcp/`. The backend discovers the server's tools and exposes read-only repository, code, issue, pull-request, commit, and workflow lookups to the selected model for relevant GitHub questions. Mutating tools are filtered out.

Set these backend-only Vercel environment variables:

- `GITHUB_MCP_URL=https://api.githubcopilot.com/mcp/`
- `GITHUB_MCP_TOKEN=` a GitHub personal access token

Create a fine-grained token limited to only the repositories KhasiGPT should inspect, with read-only access to repository contents, metadata, issues, pull requests, and Actions as needed. Add it in Vercel Project Settings → Environment Variables, then redeploy. Never put the token in browser code, the repository, or chat. The sidebar health indicator reports whether the connection is configured. GitHub MCP tool execution is model-directed and limited to a small number of read-only calls per chat request.

The GitHub remote MCP server supports PAT authentication; see the [official GitHub MCP Server documentation](https://github.com/github/github-mcp-server).

## Current retrieval limitation

The local repository index currently uses SQLite FTS5 keyword retrieval (not semantic/vector retrieval). On first knowledge request, the app attempts to sync approved text files from the public `Khasi_Language` and `Khasi_Culture_Research` repositories, then builds the index. On Vercel, the generated SQLite database and mirrored files use ephemeral `/tmp` storage, so cold instances may rebuild them. A five-minute due-check detects repository commits; this is opportunistic request-time sync, not a guaranteed background scheduler. For prompts detected as Khasi, the app also performs a live DuckDuckGo web search and passes a small set of attributed search snippets to the model. Search snippets are unverified leads, not proof of correct Khasi. The model remains responsible for composing the answer. The app does not download third-party corpora or dictionary contents. Semantic retrieval, persistent shared storage, full-page source verification, and a populated native-speaker-reviewed Khasi evaluation set remain future work.

## API
- `GET /api/health`
- `GET /api/models`
- `GET /api/sources`
- `POST /api/chat`

## Research principles

Do not invent sources or cultural facts. Distinguish documented evidence, oral tradition, scholarly interpretation, contested claims, and uncertainty. Do not conflate Khasi, Pnar/Jaintia, War, Bhoi, or other communities and dialects. Respect source licensing, consent, privacy, and access restrictions.
