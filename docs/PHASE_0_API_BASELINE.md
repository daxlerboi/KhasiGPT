# KhasiGPT API Baseline

This document records the existing FastAPI contract before Phase 1 refactoring. Keep these behaviours stable while extracting modules unless a separately reviewed API version change is agreed.

## GET /

Serves the browser frontend from the selected `WEB_DIR`.

## GET /api/health

Current response fields:

- `status`: service status string.
- `nvidia_configured`: boolean; reports whether the environment contains a non-empty NVIDIA key. Never return the key itself.
- `github_mcp_configured`: boolean.
- `default_model`: configured default model ID.
- `indexed_database_exists`: boolean.
- `language_repository`: repository sync status and metadata.

## GET /api/models

Current response fields:

- `default`: resolved default model ID.
- `models`: array of model descriptors (`id`, `provider`, `label`).
- `source`: discovery source such as account, allowlist, or catalogue.
- `discovery_error`: optional diagnostic string.
- `count`: number of returned model descriptors.

Important: a discovered ID is not proof that the model supports the chat endpoint. Phase 3 must add compatibility verification before presenting models as selectable/verified.

## GET /api/sources

Returns:

- `count`: number of indexed documents.
- `sources`: array of `path`, `title`, and `characters`.

This currently exposes indexed source metadata, not full document contents.

## POST /api/chat

Request model:

| Field | Type | Constraints / default |
|---|---|---|
| `message` | string | required, 1–12,000 characters |
| `history` | array | optional, max 20; each item has role and content |
| `history[].role` | string | `user` or `assistant` |
| `history[].content` | string | 1–12,000 characters |
| `model` | string | defaults to configured default model |
| `language` | string | `auto`, `khasi`, `english`, or `bilingual`; defaults to `auto` |

Response fields:

- `answer`: generated assistant answer.
- `model`: model ID actually used.
- `language`: effective response language.
- `retrieval`: current retrieval mode/status string.
- `web_search_performed`: boolean.
- `github_mcp_used`: boolean.
- `citations`: array of repository or web citation descriptors.

Errors are currently raised through FastAPI HTTP errors. Provider HTTP errors are mapped to HTTP 502; missing NVIDIA configuration is HTTP 503.

## History

There is no server-side history API in the current backend. The browser app stores up to 50 conversations in localStorage under `khasigpt.browserHistory.v1`. This is device/browser-local persistence and should remain the fallback until a persistence decision is made.

## Baseline compatibility requirements

- Existing frontend requests to `/api/chat` must continue working during Phase 1.
- Existing `GET /api/models` and `GET /api/health` consumers must not break.
- The `/api/chat` response must preserve the actual model ID and citation metadata.
- No API response may contain provider secrets.
- Any intentional contract change must be documented and tested before frontend migration.
