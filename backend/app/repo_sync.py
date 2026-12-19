from __future__ import annotations
"""Mirror and index approved text data from the public Khasi_Language repository."""
import base64, json, os, shutil, time
from pathlib import Path
from urllib.request import Request, urlopen

APP_DIR = Path(__file__).resolve().parent
SYNC_DIR = Path("/tmp/khasi_language_repo") if os.getenv("VERCEL") == "1" else APP_DIR / ".khasi_language_repo"
REPO = os.getenv("KHASI_LANGUAGE_REPO", "daxlerboi/Khasi_Language")
BRANCH = os.getenv("KHASI_LANGUAGE_BRANCH", "main")
TOKEN = os.getenv("KHASI_LANGUAGE_TOKEN", "").strip()  # Optional: only needed if the repository becomes private.
CHECK_INTERVAL = int(os.getenv("KHASI_LANGUAGE_SYNC_INTERVAL", "300"))
PREFIXES = ("research/", "sources/", "data/", "governance/", "evaluation/")
SUFFIXES = {".md", ".txt", ".json", ".jsonl", ".csv"}
MAX_FILE, MAX_TOTAL = 2_000_000, 15_000_000
_last_check, _last_commit, _last_sync_at, _last_error, _last_count = 0.0, "", "", "", 0


def _headers():
    h = {"Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "KhasiGPT-language-sync"}
    if TOKEN:
        h["Authorization"] = f"Bearer {TOKEN}"
    return h


def _json(url):
    with urlopen(Request(url, headers=_headers()), timeout=25) as r:
        return json.loads(r.read().decode("utf-8"))


def _blob(url):
    data = _json(url)
    if data.get("encoding") != "base64":
        raise RuntimeError("Unsupported GitHub blob encoding")
    return base64.b64decode(data["content"])


def status():
    return {
        "repository": REPO,
        "branch": BRANCH,
        "configured": True,
        "access_mode": "token" if TOKEN else "public_anonymous_read",
        "last_synced_commit": _last_commit or None,
        "last_synced_at": _last_sync_at or None,
        "indexed_files": _last_count,
        "last_error": _last_error or None,
        "sync_interval_seconds": CHECK_INTERVAL,
    }


def refresh_if_due(db_path, build_index):
    global _last_check, _last_commit, _last_sync_at, _last_error, _last_count
    now = time.monotonic()
    if now - _last_check < CHECK_INTERVAL:
        return False
    _last_check = now
    try:
        api = f"https://api.github.com/repos/{REPO}"
        commit = _json(f"{api}/commits/{BRANCH}")
        sha = commit["sha"]
        if sha == _last_commit and Path(db_path).exists():
            return False
        tree = _json(f"{api}/git/trees/{commit['commit']['tree']['sha']}?recursive=1")
        if tree.get("truncated"):
            raise RuntimeError("Repository tree truncated; refusing partial sync")
        chosen = []
        for item in tree.get("tree", []):
            path = item.get("path", "")
            if item.get("type") != "blob" or not path.startswith(PREFIXES):
                continue
            if Path(path).suffix.lower() not in SUFFIXES or ".template." in Path(path).name:
                continue
            size = int(item.get("size", 0))
            if size <= MAX_FILE:
                chosen.append((path, item["sha"], size))
        if not chosen:
            raise RuntimeError("No eligible language knowledge files found")
        if sum(item[2] for item in chosen) > MAX_TOTAL:
            raise RuntimeError("Language files exceed 15 MB safety limit")
        stage = SYNC_DIR.with_name(SYNC_DIR.name + "_staging")
        if stage.exists():
            shutil.rmtree(stage)
        stage.mkdir(parents=True, exist_ok=True)
        for path, blob_sha, _ in chosen:
            dest = stage / path
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(_blob(f"{api}/git/blobs/{blob_sha}"))
        if SYNC_DIR.exists():
            shutil.rmtree(SYNC_DIR)
        stage.rename(SYNC_DIR)
        count = build_index(db_path, SYNC_DIR)
        if count <= 0:
            raise RuntimeError("Synced corpus produced an empty index")
        _last_commit = sha
        _last_sync_at = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        _last_count = count
        _last_error = ""
        return True
    except Exception as exc:
        _last_error = f"{type(exc).__name__}: {exc}"
        return False
