from __future__ import annotations
import json, os, re, sqlite3
from pathlib import Path
APP_DIR = Path(__file__).resolve().parent
REPO_ROOT = APP_DIR.parents[1]
def resolve_knowledge_dir() -> Path:
    configured = os.getenv("KNOWLEDGE_DIR")
    if configured: return Path(configured)
    candidates = (APP_DIR / "knowledge_base", REPO_ROOT / "knowledge_base", REPO_ROOT / "backend" / "knowledge_base")
    return next((path for path in candidates if path.is_dir()), candidates[0])
KNOWLEDGE_DIR = resolve_knowledge_dir()
DB_DEFAULT = "/tmp/khasi_gpt.db" if os.getenv("VERCEL") == "1" else str(REPO_ROOT / "data" / "khasi_gpt.db")
TEXT_EXTENSIONS = {".md", ".txt", ".json", ".jsonl", ".csv"}
def clean_text(text: str) -> str:
    text = re.sub(r"`{3}.*?`{3}", " ", text, flags=re.DOTALL)
    text = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", text)
    text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"[#>*_~|]", " ", text)
    return re.sub(r"\s+", " ", text).strip()
def markdown_documents(knowledge_dir: Path | None = None):
    root = knowledge_dir or KNOWLEDGE_DIR
    if not root.is_dir(): raise FileNotFoundError(f"Knowledge directory not found: {root}")
    for path in root.rglob("*"):
        if not path.is_file() or path.suffix.lower() not in TEXT_EXTENSIONS: continue
        relative = path.relative_to(root)
        if any(part.startswith(".") for part in relative.parts) or ".template." in path.name: continue
        raw = path.read_text(encoding="utf-8", errors="replace")
        content = clean_text(raw)
        if not content: continue
        match = re.search(r"^#\s+(.+)$", raw, flags=re.MULTILINE)
        title = match.group(1).strip() if match else path.stem.replace("-", " ").replace("_", " ").title()
        yield str(relative), title, content
def registry_documents(knowledge_dir: Path | None = None):
    root = knowledge_dir or KNOWLEDGE_DIR
    for path in root.rglob("source_registry.json"):
        try: registry = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            print(f"Skipping invalid source registry {path}: {exc}"); continue
        for source in registry.get("sources", []):
            title = str(source.get("name") or source.get("id") or "Khasi research source")
            fields = [f"Source: {title}", f"ID: {source.get('id', '')}", f"Description: {source.get('description', '')}",
                f"Publisher: {source.get('publisher_or_host', '')}", f"URL: {source.get('url') or source.get('evidence_url', '')}",
                f"Resource type: {source.get('resource_type', '')}", f"Research value: {', '.join(source.get('research_value', []))}",
                f"Access status: {source.get('access_status', '')}", f"Reuse status: {source.get('reuse_status', '')}",
                f"Licence: {source.get('licence_reported_for_public_preview', 'Not established in registry')}",
                f"Limitations: {' '.join(source.get('limitations', []))}",
                f"Reported coverage: {json.dumps(source.get('reported_coverage', {}), ensure_ascii=False)}"]
            yield f"{path.relative_to(root)}#{source.get('id', 'source')}", title, clean_text("\n".join(fields))
def build_index(db_path: str | Path | None = None, knowledge_dir: Path | None = None) -> int:
    target = Path(db_path or os.getenv("KHASIGPT_DB", DB_DEFAULT)); target.parent.mkdir(parents=True, exist_ok=True)
    documents = list(markdown_documents(knowledge_dir)) + list(registry_documents(knowledge_dir))
    by_path = {path: (path, title, content) for path, title, content in documents}
    with sqlite3.connect(target) as conn:
        conn.execute("DROP TABLE IF EXISTS document_search"); conn.execute("DROP TABLE IF EXISTS documents")
        conn.execute("CREATE TABLE documents (id INTEGER PRIMARY KEY, path TEXT NOT NULL UNIQUE, title TEXT NOT NULL, content TEXT NOT NULL)")
        conn.execute("CREATE VIRTUAL TABLE document_search USING fts5(title, content, content='documents', content_rowid='id')")
        for path, title, content in by_path.values():
            cur = conn.execute("INSERT INTO documents(path,title,content) VALUES (?,?,?)", (path, title, content))
            conn.execute("INSERT INTO document_search(rowid,title,content) VALUES (?,?,?)", (cur.lastrowid, title, content))
    return len(by_path)
