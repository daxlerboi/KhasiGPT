# KhasiGPT 2.0 — Phase 0 Architecture Audit

**Status:** Repository and deployment baseline  
**Branch:** `main` (baseline commit: `a67e9ef7cb574f3b4f0c6282796e218f003c2563`)  
**Working branch:** `main`  
**Production project:** `khasi-gpt`  
**Production domain:** `https://khasi-gpt.vercel.app`

## Goals

Establish a safe, evidence-based baseline before refactoring. Preserve the existing production deployment, NVIDIA secret configuration, knowledge repositories, and working chat behaviour.

## Confirmed deployment baseline

- Vercel project `khasi-gpt` is linked to `daxlerboi/KhasiGPT`.
- The latest inspected production deployment was READY, sourced from `main` at `a67e9ef`, and carried the `khasi-gpt.vercel.app` alias.
- The project framework is FastAPI and the production function region is `iad1`.
- The repository root contains the active-looking `vercel.json`, which includes `scripts/**` and `knowledge_base/**` for `backend/app/main.py`.
- A second `backend/vercel.json` exists, but its role in the current production project has not been established.
- The Vercel project API response did not expose the configured root directory/build settings. Do not assume a root-directory value until verified in the Vercel project settings or deployment build details.
- The NVIDIA key is configured in the Vercel Production environment. Secret values must remain masked and must never be copied into repository documentation.

## Confirmed repository observations

- FastAPI application: `backend/app/main.py`.
- Main browser frontend: root `web/`. At runtime, `main.py` prefers `REPO_ROOT/web` when that directory exists and falls back to `backend/app/web`.
- A second frontend copy exists at `backend/app/web/`; it is not the preferred frontend when root `web/` is present.
- Gradio Space entry point: root `app.py`; it imports chat logic from `backend.app.main`.
- Repository sync: `backend/app/repo_sync.py`.
- Knowledge ingestion/indexing: `backend/app/ingest.py` and `scripts/ingest.py`.
- Web research: `backend/app/web_research.py`.
- GitHub MCP integration: `backend/app/github_mcp.py`.
- Root `knowledge_base/` and `backend/knowledge_base/` contain matching duplicated language-reference subtrees in the inspected Git tree. `backend/app/knowledge_base/` is another, smaller knowledge directory.
- Ingestion currently checks knowledge directories in this order: `backend/app/knowledge_base/`, root `knowledge_base/`, then `backend/knowledge_base/`. This makes the first directory authoritative when present, regardless of which duplicate has the freshest content.
- SQLite FTS5 is the current retrieval engine; there is no semantic/vector retrieval implementation in the inspected ingestion path.
- NVIDIA discovery, model selection, chat completion, and retry logic are coupled to `main.py`.
- Browser conversation history is stored in `localStorage`; there is no history API or server-side conversation persistence in the inspected FastAPI routes.

## Runtime and data-flow risks

1. **Request-time source sync:** `search_knowledge()` calls `ensure_knowledge_index()`, which invokes the repository sync due-check on every chat request. When the five-minute interval is due (or a serverless instance is cold), that path can perform GitHub API calls, download repository blobs, and rebuild the SQLite index during a user request.
2. **Serverless filesystem:** On Vercel, the SQLite database and mirrored repository files are placed under `/tmp`. Treat them as instance-local ephemeral cache, not durable storage or a globally shared index.
3. **Index replacement:** Ingestion currently drops and recreates the FTS/document tables in the target database. Review atomicity and last-known-good recovery before changing this pipeline.
4. **Duplicate knowledge sources:** Multiple knowledge directories exist and ingestion precedence can silently select a stale or incomplete copy. Establish one canonical source and an explicit migration plan before deleting files.
5. **Model compatibility:** A model returned by a provider catalogue is not automatically compatible with the chat-completions endpoint or request parameters. Expose only models that pass endpoint compatibility checks.
6. **History durability:** localStorage history is browser-specific and has no cross-device sync. Define privacy, persistence, export, and deletion requirements before adding remote storage.
7. **Frontend rendering:** Current message rendering assigns answer text through `textContent`, so Markdown is not rendered. Citation data is accepted by `addMessage()` but is not currently rendered as source links.
8. **Gradio model list:** The Gradio UI imports `AVAILABLE_MODELS` at startup, so it does not automatically share the browser application's live model-discovery behaviour.
9. **Deployment configuration:** Root and backend Vercel configs differ. Establish which configuration is active and eliminate ambiguity only after confirming deployment behaviour.

## Existing automated checks

The repository has `.github/workflows/ci.yml`, which currently runs on pushes to `main` and pull requests targeting `main`. It installs backend requirements, compiles Python modules, builds the local knowledge index, imports the FastAPI app, and checks SQLite FTS5 availability.

No dedicated application test suite or frontend automated tests were found in the inspected repository tree. The current CI does not test chat/model API contracts, citation rendering, conversation history, responsive navigation, or provider compatibility.

## Current API contract inventory

- `GET /`: serves the browser application.
- `GET /api/health`: returns service status, NVIDIA configuration presence, default model, database existence, and repository sync status.
- `GET /api/models`: returns the default model, model list, source, discovery error, and count.
- `GET /api/sources`: returns indexed document metadata.
- `POST /api/chat`: accepts message, optional role/content history, model ID, and response language; returns answer, actual model, effective language, retrieval mode, web-search flag, GitHub MCP flag, and citations.
- There is currently no server-side conversation-history endpoint.

See `docs/PHASE_0_API_BASELINE.md` for the detailed request/response baseline.

## Initial architectural direction

Target a modular monolith, not microservices:

- API routes: chat, models, history, sources, health.
- Provider layer: provider interface, NVIDIA adapter, model registry.
- Services: chat orchestration, language handling, retrieval, citations, conversations.
- Knowledge pipeline: source sync, ingestion, indexing, search.
- Schemas: validated request/response contracts.
- Tests: unit, integration, and production smoke tests.

Keep the current FastAPI + vanilla frontend stack initially. Avoid adding a framework, vector database, authentication system, or paid always-on infrastructure until a measured requirement justifies it.

## Phase 0 completion checklist

- [x] Confirm work is being carried out directly on `main`, as requested.
- [x] Record initial architecture observations.
- [x] Identify linked Vercel project, production domain, latest production commit, framework, and root Vercel config.
- [x] Map the frontend selection logic, Gradio entry point, backend entry point, and knowledge directory precedence.
- [x] Inspect current API request/response contracts.
- [x] Identify existing CI checks and confirm there is no dedicated application test suite in the inspected tree.
- [x] Record relevant environment variable names without exposing secret values.
- [ ] Confirm Vercel root-directory/build settings and the role of the second Vercel config.
- [ ] Add focused baseline tests for chat/model API contracts and retrieval.
- [ ] Define production smoke tests for chat, models, history, retrieval, and mobile frontend.
- [ ] Approve the migration sequence before changing runtime code.

## Change policy

- Work directly on `main` as requested; keep changes small, documented, and verified before deployment.
- Do not modify, print, or replace production secrets.
- Do not delete duplicated files until usage is proven absent.
- Keep API contracts stable during the first backend extraction.
- Make small commits with tests and inspectable diffs.
- Deploy preview first; promote only after smoke tests pass.

## Phase 0 exit criteria

Phase 0 is complete when the active runtime paths, deployment configuration, API contracts, data lifecycle, secret names, and baseline tests are documented well enough that the next phase can be implemented without guessing.


## Environment variable inventory

Names found in `.env.example` and inspected runtime modules (values intentionally excluded):

- NVIDIA/provider: `NVIDIA_API_KEY`, `NVIDIA_BASE_URL`, `DEFAULT_MODEL`, `AVAILABLE_MODELS`, `TEMPERATURE`, `MAX_OUTPUT_TOKENS`.
- Knowledge/index: `KHASIGPT_DB`, `KNOWLEDGE_DIR`, `KHASI_LANGUAGE_REPO`, `KHASI_LANGUAGE_BRANCH`, `KHASI_LANGUAGE_TOKEN`, `KHASI_LANGUAGE_SYNC_INTERVAL`.
- Optional GitHub MCP: `GITHUB_MCP_URL`, `GITHUB_MCP_TOKEN`.
- Runtime detection: `VERCEL`.

This is a name inventory only. It does not assert that every variable is set in every Vercel environment. The production NVIDIA key was independently confirmed as configured; its value remains secret.

## Proposed baseline smoke-test plan

Before Phase 1 changes runtime code, record current outcomes for:

1. `GET /`: frontend returns successfully and static assets load.
2. `GET /api/health`: expected health fields are present; no secret value is returned.
3. `GET /api/models`: response is bounded in time, has a valid default, and identifies whether the list came from account discovery, allowlist, or fallback.
4. `POST /api/chat`: English, Khasi, and bilingual requests return the documented response shape; provider failure produces a useful error.
5. `GET /api/sources`: returns source metadata without leaking full document content.
6. History: create, reopen, delete one conversation, clear history, reload page; verify localStorage behaviour.
7. Mobile: open/close sidebar, select a saved conversation, send a prompt, and verify the composer remains accessible.
8. Knowledge: cold instance and due-sync path complete within the configured request budget; failed sync leaves a usable previous index.
9. Gradio: confirm the Space entry point still imports and runs independently from the Vercel frontend.

These are planned checks, not claimed test results. Record actual status, response time, and relevant deployment commit when executed.
