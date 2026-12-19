from __future__ import annotations

import json
import os
import re
import sqlite3
import tempfile
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")
KNOWLEDGE_DIR = Path(os.getenv("KNOWLEDGE_DIR", "knowledge_base"))
if not KNOWLEDGE_DIR.is_absolute():
    KNOWLEDGE_DIR = ROOT / KNOWLEDGE_DIR
DB_PATH = Path(os.getenv("KHASIGPT_DB", "data/khasi_gpt.db"))
if not DB_PATH.is_absolute():
    DB_PATH = ROOT / DB_PATH

CHUNK_CHARS = int(os.getenv("CHUNK_CHARS", "1100"))
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", "160"))
ENABLE_SEMANTIC = os.getenv("ENABLE_SEMANTIC_SEARCH", "false").lower() in {"1", "true", "yes"}
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "MWirelabs/ne-embed")


def clean_text(text: str) -> str:
    text = re.sub(r"`{3}.*?`{3}", " ", text, flags=re.DOTALL)
    text = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", text)
    text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"^\s*[-*_]{3,}\s*$", " ", text, flags=re.MULTILINE)
    text = re.sub(r"[>*_~|]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def split_markdown(raw: str, chunk_chars: int = CHUNK_CHARS, overlap: int = CHUNK_OVERLAP) -> list[tuple[str, str]]:
    """Return (nearest heading, text) chunks without splitting at arbitrary document offsets first."""
    if chunk_chars < 200:
        raise ValueError("CHUNK_CHARS must be at least 200.")
    if overlap < 0 or overlap >= chunk_chars:
        raise ValueError("CHUNK_OVERLAP must be between 0 and CHUNK_CHARS - 1.")
    sections: list[tuple[str, list[str]]] = []
    heading = "Introduction"
    paragraphs: list[str] = []
    for line in raw.splitlines():
        match = re.match(r"^#{1,6}\s+(.+?)\s*#*\s*$", line)
        if match:
            if paragraphs:
                sections.append((heading, paragraphs))
                paragraphs = []
            heading = match.group(1).strip()
        elif line.strip():
            paragraphs.append(line.strip())
        elif paragraphs and paragraphs[-1] != "":
            paragraphs.append("")
    if paragraphs:
        sections.append((heading, paragraphs))

    output: list[tuple[str, str]] = []
    for section_heading, section_paragraphs in sections:
        text = clean_text("\n".join(section_paragraphs))
        if not text:
            continue
        # Prefer paragraph boundaries; split oversized paragraphs with a character window.
        units: list[str] = []
        for paragraph in re.split(r"\s{2,}|(?<=[.!?])\s+", text):
            paragraph = paragraph.strip()
            if not paragraph:
                continue
            while len(paragraph) > chunk_chars:
                units.append(paragraph[:chunk_chars])
                paragraph = paragraph[max(1, chunk_chars - overlap):]
            units.append(paragraph)
        current = ""
        for unit in units:
            candidate = f"{current} {unit}".strip()
            if current and len(candidate) > chunk_chars:
                output.append((section_heading, current))
                tail = current[-overlap:] if overlap else ""
                current = f"{tail} {unit}".strip()
            else:
                current = candidate
        if current:
            output.append((section_heading, current))
    return output


def load_encoder():
    try:
        from sentence_transformers import SentenceTransformer
    except ImportError as exc:
        raise RuntimeError(
            "Semantic indexing is enabled, but sentence-transformers is missing. "
            "Install backend/requirements-embeddings.txt."
        ) from exc
    return SentenceTransformer(EMBEDDING_MODEL, device=os.getenv("EMBEDDING_DEVICE", "cpu"))


def collect_documents() -> list[dict]:
    documents = []
    for path in sorted(KNOWLEDGE_DIR.rglob("*.md")):
        if any(part.startswith(".") for part in path.relative_to(KNOWLEDGE_DIR).parts):
            continue
        raw = path.read_text(encoding="utf-8", errors="replace")
        match = re.search(r"^#\s+(.+)$", raw, flags=re.MULTILINE)
        title = match.group(1).strip() if match else path.stem.replace("-", " ").title()
        chunks = split_markdown(raw)
        if chunks:
            documents.append({
                "path": str(path.relative_to(ROOT)),
                "title": title,
                "chunks": chunks,
            })
    return documents


def main() -> None:
    KNOWLEDGE_DIR.mkdir(parents=True, exist_ok=True)
    documents = collect_documents()
    total_chunks = sum(len(document["chunks"]) for document in documents)
    encoder = load_encoder() if ENABLE_SEMANTIC and total_chunks else None
    all_texts = [chunk for document in documents for _, chunk in document["chunks"]]
    vectors: list[str | None] = [None] * len(all_texts)
    if encoder:
        embeddings = encoder.encode(
            all_texts, batch_size=int(os.getenv("EMBEDDING_BATCH_SIZE", "16")),
            normalize_embeddings=True, convert_to_numpy=True, show_progress_bar=True,
        )
        vectors = [json.dumps(vector.astype(float).tolist(), separators=(",", ":")) for vector in embeddings]

    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary_name = tempfile.mkstemp(prefix=DB_PATH.stem + "-", suffix=".tmp", dir=DB_PATH.parent)
    os.close(fd)
    temporary_path = Path(temporary_name)
    try:
        with sqlite3.connect(temporary_path) as conn:
            conn.execute("PRAGMA journal_mode=DELETE")
            conn.execute("""CREATE TABLE sources (
                id INTEGER PRIMARY KEY, path TEXT NOT NULL UNIQUE, title TEXT NOT NULL
            )""")
            conn.execute("""CREATE TABLE chunks (
                id INTEGER PRIMARY KEY, source_id INTEGER NOT NULL REFERENCES sources(id),
                chunk_index INTEGER NOT NULL, heading TEXT NOT NULL, content TEXT NOT NULL,
                embedding TEXT, UNIQUE(source_id, chunk_index)
            )""")
            conn.execute("""CREATE VIRTUAL TABLE chunk_search USING fts5(
                heading, title, content, content='chunks', content_rowid='id',
                tokenize='unicode61 remove_diacritics 0'
            )""")
            vector_index = 0
            for document in documents:
                source_cursor = conn.execute(
                    "INSERT INTO sources(path,title) VALUES (?,?)",
                    (document["path"], document["title"]),
                )
                source_id = source_cursor.lastrowid
                for chunk_index, (heading, content) in enumerate(document["chunks"]):
                    vector = vectors[vector_index]
                    vector_index += 1
                    cursor = conn.execute(
                        """INSERT INTO chunks(source_id,chunk_index,heading,content,embedding)
                           VALUES (?,?,?,?,?)""",
                        (source_id, chunk_index, heading, content, vector),
                    )
                    conn.execute(
                        "INSERT INTO chunk_search(rowid,heading,title,content) VALUES (?,?,?,?)",
                        (cursor.lastrowid, heading, document["title"], content),
                    )
            conn.commit()
        os.replace(temporary_path, DB_PATH)
    finally:
        if temporary_path.exists():
            temporary_path.unlink()
    semantic_count = sum(value is not None for value in vectors)
    print(
        f"Indexed {len(documents)} Markdown sources into {total_chunks} chunks "
        f"({semantic_count} semantic vectors) at {DB_PATH}"
    )


if __name__ == "__main__":
    main()
