from __future__ import annotations

import os
import re
import sqlite3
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


def clean_text(text: str) -> str:
    text = re.sub(r"\x60{3}.*?\x60{3}", " ", text, flags=re.DOTALL)
    text = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", text)
    text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"[#>*_~|]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def main() -> None:
    KNOWLEDGE_DIR.mkdir(parents=True, exist_ok=True)
    documents = []
    for path in KNOWLEDGE_DIR.rglob("*.md"):
        if any(part.startswith(".") for part in path.relative_to(KNOWLEDGE_DIR).parts):
            continue
        raw = path.read_text(encoding="utf-8", errors="replace")
        content = clean_text(raw)
        if not content:
            continue
        match = re.search(r"^#\s+(.+)$", raw, flags=re.MULTILINE)
        title = match.group(1).strip() if match else path.stem.replace("-", " ").title()
        documents.append((str(path.relative_to(ROOT)), title, content))

    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("DROP TABLE IF EXISTS document_search")
        conn.execute("DROP TABLE IF EXISTS documents")
        conn.execute("CREATE TABLE documents (id INTEGER PRIMARY KEY, path TEXT NOT NULL UNIQUE, title TEXT NOT NULL, content TEXT NOT NULL)")
        conn.execute("CREATE VIRTUAL TABLE document_search USING fts5(title, content, content='documents', content_rowid='id')")
        for path, title, content in documents:
            cur = conn.execute("INSERT INTO documents(path,title,content) VALUES (?,?,?)", (path,title,content))
            conn.execute("INSERT INTO document_search(rowid,title,content) VALUES (?,?,?)", (cur.lastrowid,title,content))
    print(f"Indexed {len(documents)} Markdown documents into {DB_PATH}")


if __name__ == "__main__":
    main()
