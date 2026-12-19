from __future__ import annotations

"""Manually mirror approved research files from the private Khasi_Language repo.

Set KHASI_LANGUAGE_TOKEN to a GitHub token with read access to that repository.
The token is read from the environment only and is never written to disk.
"""

import base64
import json
import os
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
REPO = os.getenv("KHASI_LANGUAGE_REPO", "daxlerboi/Khasi_Language")
BRANCH = os.getenv("KHASI_LANGUAGE_BRANCH", "main")
TOKEN = os.getenv("KHASI_LANGUAGE_TOKEN", "").strip()
DEST = ROOT / "knowledge_base" / "language_reference"
APPROVED_PATHS = [
    "research/language_profile.md",
    "research/rag_design.md",
    "sources/source_registry.json",
    "governance/licensing.md",
    "evaluation/README.md",
    "data/README.md",
]


def github_get(path: str) -> dict:
    url = f"https://api.github.com/repos/{REPO}/contents/{path}?ref={BRANCH}"
    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "KhasiGPT-language-kb-sync",
    }
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    request = Request(url, headers=headers)
    try:
        with urlopen(request, timeout=30) as response:
            return json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        raise RuntimeError(
            f"GitHub returned HTTP {exc.code} for {path}. "
            "For a private repository, set KHASI_LANGUAGE_TOKEN with read access."
        ) from exc
    except URLError as exc:
        raise RuntimeError(f"Could not reach GitHub: {exc}") from exc


def main() -> None:
    DEST.mkdir(parents=True, exist_ok=True)
    for relative_path in APPROVED_PATHS:
        item = github_get(relative_path)
        if item.get("type") != "file" or item.get("encoding") != "base64":
            raise RuntimeError(f"Unexpected GitHub contents response for {relative_path}")
        raw = base64.b64decode(item["content"])
        target = DEST / relative_path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(raw)
        print(f"Synced {relative_path} ({len(raw)} bytes)")
    print("Sync complete. Rebuild the local search index with: python scripts/ingest.py")


if __name__ == "__main__":
    main()
