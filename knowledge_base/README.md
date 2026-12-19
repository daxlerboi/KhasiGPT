# KhasiGPT knowledge base

Place Markdown documents here, or clone/copy your permitted research documents into this folder. The indexer scans nested `.md` files and records their relative paths for source attribution.

To connect the separate `Khasi_Culture_Research` repository locally, clone it into a separate folder and copy the relevant Markdown research files into this directory, preserving their folder structure. Do not copy restricted, private, or unlicensed material. Rebuild the index with `python scripts/ingest.py` after adding or changing documents.

The first indexer currently reads Markdown only. Structured JSONL bibliography metadata, PDFs, scanned documents, and image OCR are not indexed yet.