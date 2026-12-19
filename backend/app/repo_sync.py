from __future__ import annotations
"""Mirror public Khasi language and culture research repositories into one searchable index."""
import base64, json, os, shutil, time
from pathlib import Path
from urllib.request import Request, urlopen

APP_DIR = Path(__file__).resolve().parent
SYNC_DIR = Path("/tmp/khasi_knowledge_repos") if os.getenv("VERCEL") == "1" else APP_DIR / ".khasi_knowledge_repos"
LANGUAGE_REPO = os.getenv("KHASI_LANGUAGE_REPO", "daxlerboi/Khasi_Language")
LANGUAGE_BRANCH = os.getenv("KHASI_LANGUAGE_BRANCH", "main")
CULTURE_REPO = os.getenv("KHASI_CULTURE_REPO", "daxlerboi/Khasi_Culture_Research")
CULTURE_BRANCH = os.getenv("KHASI_CULTURE_BRANCH", "main")
TOKEN = os.getenv("KHASI_LANGUAGE_TOKEN", "").strip()  # Optional for public repositories.
CHECK_INTERVAL = int(os.getenv("KHASI_LANGUAGE_SYNC_INTERVAL", "300"))
LANGUAGE_PREFIXES = ("research/", "sources/", "data/", "governance/", "evaluation/")
TEXT_SUFFIXES = {".md", ".txt", ".json", ".jsonl", ".csv"}
MAX_FILE, MAX_TOTAL = 2_000_000, 30_000_000
_last_check, _last_commits, _last_sync_at, _last_error = 0.0, {}, "", ""
_last_counts = {"language": 0, "culture": 0}


def _headers():
    h = {"Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "KhasiGPT-knowledge-sync"}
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


def _repo_files(repo, branch, kind):
    api = f"https://api.github.com/repos/{repo}"
    commit = _json(f"{api}/commits/{branch}")
    sha = commit["sha"]
    tree = _json(f"{api}/git/trees/{commit['commit']['tree']['sha']}?recursive=1")
    if tree.get("truncated"):
        raise RuntimeError(f"{repo}: repository tree truncated; refusing partial sync")
    chosen = []
    for item in tree.get("tree", []):
        path = item.get("path", "")
        if item.get("type") != "blob" or Path(path).suffix.lower() not in TEXT_SUFFIXES:
            continue
        if ".template." in Path(path).name or "/schemas/" in f"/{path}/":
            continue
        if kind == "language":
            if not path.startswith(LANGUAGE_PREFIXES):
                continue
        else:
            # Culture archive: substantive Markdown chapters plus its structured source register.
            if not (path.endswith(".md") or path == "metadata/sources.jsonl"):
                continue
        size = int(item.get("size", 0))
        if 0 < size <= MAX_FILE:
            chosen.append((path, item["sha"], size))
    return sha, api, chosen


def status():
    return {
        "configured": True,
        "access_mode": "token" if TOKEN else "public_anonymous_read",
        "repositories": {
            "language": {"repository": LANGUAGE_REPO, "branch": LANGUAGE_BRANCH,
                         "last_synced_commit": _last_commits.get("language"),
                         "indexed_files": _last_counts["language"]},
            "culture": {"repository": CULTURE_REPO, "branch": CULTURE_BRANCH,
                        "last_synced_commit": _last_commits.get("culture"),
                        "indexed_files": _last_counts["culture"]},
        },
        "last_synced_at": _last_sync_at or None,
        "indexed_files": sum(_last_counts.values()),
        "last_error": _last_error or None,
        "sync_interval_seconds": CHECK_INTERVAL,
    }


def refresh_if_due(db_path, build_index, force=False):
    global _last_check, _last_commits, _last_sync_at, _last_error, _last_counts
    now = time.monotonic()
    if not force and now - _last_check < CHECK_INTERVAL:
        return False
    _last_check = now
    try:
        configs = [
            ("language", LANGUAGE_REPO, LANGUAGE_BRANCH),
            ("culture", CULTURE_REPO, CULTURE_BRANCH),
        ]
        snapshots = {}
        total_size = 0
        for kind, repo, branch in configs:
            sha, api, files = _repo_files(repo, branch, kind)
            if not files:
                raise RuntimeError(f"{repo}: no eligible knowledge files found")
            total_size += sum(entry[2] for entry in files)
            snapshots[kind] = (sha, api, files)
        if total_size > MAX_TOTAL:
            raise RuntimeError("Combined knowledge repositories exceed the 30 MB safety limit")
        if all(_last_commits.get(kind) == snapshots[kind][0] for kind, _, _ in configs) and Path(db_path).exists():
            return False

        stage = SYNC_DIR.with_name(SYNC_DIR.name + "_staging")
        if stage.exists():
            shutil.rmtree(stage)
        counts = {}
        for kind, repo, branch in configs:
            sha, api, files = snapshots[kind]
            root = stage / kind
            root.mkdir(parents=True, exist_ok=True)
            for path, blob_sha, _ in files:
                dest = root / path
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(_blob(f"{api}/git/blobs/{blob_sha}"))
            counts[kind] = len(files)

        if SYNC_DIR.exists():
            shutil.rmtree(SYNC_DIR)
        stage.rename(SYNC_DIR)
        indexed = build_index(db_path, SYNC_DIR)
        if indexed <= 0:
            raise RuntimeError("Combined repositories produced an empty knowledge index")
        _last_commits = {kind: snapshots[kind][0] for kind, _, _ in configs}
        _last_counts = counts
        _last_sync_at = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        _last_error = ""
        return True
    except Exception as exc:
        _last_error = f"{type(exc).__name__}: {exc}"
        return False
