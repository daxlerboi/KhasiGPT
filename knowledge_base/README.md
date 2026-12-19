# KhasiGPT knowledge base

Place Markdown documents here, or clone/copy your permitted research documents into this folder. The indexer scans nested `.md` files and records their relative paths for source attribution.

To connect the separate `Khasi_Culture_Research` repository locally, clone it into a separate folder and copy the relevant Markdown research files into this directory, preserving their folder structure. Do not copy restricted, private, or unlicensed material. Rebuild the index with `python scripts/ingest.py` after adding or changing documents.

The first indexer currently reads Markdown only. Structured JSONL bibliography metadata, PDFs, scanned documents, and image OCR are not indexed yet.

## Imported Khasi language research

A snapshot of the separate private `daxlerboi/Khasi_Language` repository is stored under `language_reference/`. It includes language research, RAG design, source metadata, licensing guidance, data contribution rules and an evaluation plan.

The ingestion script indexes the Markdown files and each source record in `sources/source_registry.json`. It does not fetch or copy the third-party dictionaries, corpora, newspaper articles or recordings listed there. Those require separate licence and permission checks.

When the language repository changes, update this snapshot and rerun:

```bash
python scripts/ingest.py
```
