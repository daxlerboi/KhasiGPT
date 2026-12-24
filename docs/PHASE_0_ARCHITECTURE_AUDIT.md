# KhasiGPT 2.0 — Phase 0 Architecture Audit

**Status:** Initial repository audit  
**Base branch:** `main`  
**Working branch:** `refactor/khasi-gpt-2`  
**Production:** `https://khasi-gpt.vercel.app`

## Goals

Establish a safe, evidence-based baseline before refactoring. Preserve the existing production deployment, NVIDIA secret configuration, knowledge repositories, and working chat behaviour.

## Confirmed repository observations

The repository currently contains:

- A FastAPI application in `backend/app/main.py`.
- A vanilla HTML/CSS/JavaScript frontend under `web/`, with another frontend copy under `backend/app/web/`.
- A Gradio entry point at repository root in `app.py` that imports the FastAPI chat implementation.
- Repository synchronization code in `backend/app/repo_sync.py`.
- Web research code in `backend/app/web_research.py`.
- Separate root and backend Vercel configuration files.
- SQLite FTS5 retrieval and a local SQLite knowledge index.
- NVIDIA model discovery, selection, chat completion, and retry handling currently coupled into the main application module.
- Browser-local conversation history in the frontend.

## Risks to resolve before changing implementation

1. **Multiple frontend copies:** Determine which directory is served by the deployed FastAPI app and whether the other copy is still used by Gradio or another deployment. Do not delete either copy until all references and deployment paths are verified.
2. **Multiple Vercel configurations:** Confirm the active Vercel project root, build configuration, function entrypoint, and included files. Root and backend configuration must not silently diverge.
3. **Serverless storage:** Verify where the SQLite database is created and how it behaves across Vercel instances. Ephemeral filesystem storage must not be treated as durable conversation or knowledge storage.
4. **Request-time ingestion:** Repository sync and index building must be separated from latency-sensitive chat requests. Preserve the last known good index when an ingestion attempt fails.
5. **Model compatibility:** A model returned by a provider catalogue is not automatically compatible with the chat-completions endpoint or this application's parameters. Expose only models that pass provider/endpoint compatibility checks.
6. **History durability:** Current localStorage history is browser-specific. Define the intended privacy, persistence, export, and deletion behaviour before introducing remote storage.
7. **Evidence quality:** Keep bibliographic/source-register metadata distinct from actual language examples and substantive research documents.
8. **Testing baseline:** Add tests around current API contracts and retrieval behaviour before restructuring modules.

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

- [x] Create isolated refactor branch from current main.
- [x] Record initial architecture observations.
- [ ] Confirm the active Vercel project root and deployment configuration.
- [ ] Map all frontend, backend, Gradio, and knowledge-file references.
- [ ] Inspect current API request/response contracts.
- [ ] Identify existing tests and establish a baseline.
- [ ] Record environment variable names without exposing secret values.
- [ ] Define smoke tests for chat, models, history, retrieval, and mobile frontend.
- [ ] Approve the migration sequence before changing runtime code.

## Change policy

- Do not commit refactor work directly to `main`.
- Do not modify, print, or replace production secrets.
- Do not delete duplicated files until usage is proven absent.
- Keep API contracts stable during the first backend extraction.
- Make small commits with tests and inspectable diffs.
- Deploy preview first; promote only after smoke tests pass.

## Initial acceptance criteria

Phase 0 is complete when the active runtime paths, deployment configuration, API contracts, data lifecycle, secret names, and baseline tests are documented well enough that the next phase can be implemented without guessing.
