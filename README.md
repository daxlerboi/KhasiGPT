# KhasiGPT

A research-grounded Khasi knowledge assistant. Its goal is to accept Khasi and English questions, retrieve evidence from a curated knowledge base, and answer in the requested language with traceable passage citations.

## Current capabilities

- FastAPI web application and NVIDIA-compatible chat API.
- Nemotron 3 Ultra default model and server-configured model selector.
- Auto / Khasi / English / Khasi + English response modes.
- Markdown ingestion with heading-aware text chunking.
- SQLite FTS5 keyword retrieval.
- Optional multilingual semantic retrieval using **MWirelabs/NE-Embed**, which is specifically trained for Khasi and other Northeast Indian languages.
- Hybrid retrieval using reciprocal-rank fusion when semantic vectors are indexed.
- Passage-level source metadata in citations.
- Atomic index replacement: a failed ingestion does not destroy the previous database.
- Legacy document-index compatibility for existing first-version databases.

**Important:** NE-Embed is a retrieval model, not a Khasi text-generation model. It can help a Khasi query find relevant English passages and vice versa. It does not guarantee that Nemotron will generate fluent Khasi. All Khasi answer quality remains experimental and needs review by fluent speakers.

## Architecture

1. Ingest Markdown documents and preserve headings.
2. Split each source into overlapping passages.
3. Index passages in SQLite FTS5.
4. Optionally encode passages with NE-Embed and store normalized vectors in SQLite.
5. Retrieve keyword and semantic candidates, then combine rankings with reciprocal-rank fusion.
6. Send the best passages to the selected NVIDIA chat model.
7. Return answer text and passage-level citation metadata.

For small collections, semantic vectors are scored in-process from SQLite. For large collections, replace this with a vector database or indexed vector extension.

## Run locally

Requires Python 3.10+.

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r backend/requirements.txt
```

Copy `.env.example` to `.env`, set `NVIDIA_API_KEY`, and add permitted Markdown research files under `knowledge_base/`.

### Keyword-only mode (lightweight)

```bash
python scripts/ingest.py
uvicorn backend.app.main:app --reload
```

### Khasi-aware hybrid retrieval (recommended for evaluation)

Install the optional embedding dependencies:

```bash
pip install -r backend/requirements-embeddings.txt
```

Set these values in `.env`:

```dotenv
ENABLE_SEMANTIC_SEARCH=true
EMBEDDING_MODEL=MWirelabs/ne-embed
EMBEDDING_DEVICE=cpu
```

Then rebuild the index:

```bash
python scripts/ingest.py
uvicorn backend.app.main:app --reload
```

The first semantic indexing run downloads the model weights. It may take time and needs sufficient disk space and RAM. The laptop can run keyword mode without this optional model; do not enable semantic mode on a small host without checking its memory limits.

Open http://127.0.0.1:8000.

## Configuration

- `NVIDIA_API_KEY`: server-side secret; never place it in browser code or commit it.
- `AVAILABLE_MODELS`: comma-separated model IDs exposed by the server.
- `ENABLE_SEMANTIC_SEARCH`: enable dense retrieval only after installing optional dependencies and indexing vectors.
- `EMBEDDING_MODEL`: defaults to `MWirelabs/ne-embed`.
- `CHUNK_CHARS` / `CHUNK_OVERLAP`: passage size and overlap.
- `KHASIGPT_DB`: SQLite database path.
- `KNOWLEDGE_DIR`: Markdown source directory.

The configured NVIDIA chat model must be available to the API account. The model selector only exposes IDs listed in `AVAILABLE_MODELS`.

## Knowledge collection quality

Store source notes as Markdown. Use clear headings and keep source metadata in the document itself (author, title, publication, date, URL or archive reference, language, community/dialect, and permissions). Only ingest material you have permission to use. Do not treat a generated summary as an original source.

Recommended initial collection areas:
- Khasi language, grammar, vocabulary and literature.
- Khasi history and archaeology.
- Oral histories and folklore, with consent and attribution.
- Matriliny, customary institutions and social structures.
- Music, festivals, food, environment and geography.
- Separate Pnar/Jaintia, War, Bhoi and other community-specific materials rather than merging them.

## API

- `GET /api/health`
- `GET /api/models`
- `GET /api/sources`
- `POST /api/chat`

## Evaluation before public claims

Build a Khasi-English test set with native-speaker-reviewed query/answer pairs. Measure retrieval Recall@k and whether the cited passage supports the answer. Separately review Khasi fluency, spelling, terminology, factuality and distinctions between communities. Do not describe the assistant as fluent or authoritative until those tests support the claim.

## Research principles

Do not invent sources or cultural facts. Distinguish documented evidence, oral tradition, scholarly interpretation, contested claims and uncertainty. Respect source licensing, consent, privacy and access restrictions.

## References

- [MWirelabs NE-Embed model card](https://huggingface.co/MWirelabs/ne-embed) — model details, supported languages and retrieval evaluation.
- [NE-Embed announcement](https://linguistlist.org/issues/37/2264/) — description of its Northeast Indian language focus.
