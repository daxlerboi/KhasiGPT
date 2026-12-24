"""Centralised runtime configuration for the KhasiGPT FastAPI backend.

Environment-backed getters remain dynamic so secrets and tunables are read at
request time, while filesystem paths and public defaults are resolved once at
application import, matching the previous main.py behaviour.
"""
from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv


APP_DIR = Path(__file__).resolve().parent
# Locally, use the repository root. On Vercel's Python function bundle,
# the backend root is /var/task and the web assets ship beside this module.
REPO_ROOT = APP_DIR.parents[1]
ROOT = REPO_ROOT if (REPO_ROOT / "web").is_dir() else APP_DIR.parent
load_dotenv(ROOT / ".env")

WEB_DIR = ROOT / "web"
if not WEB_DIR.is_dir():
    WEB_DIR = APP_DIR / "web"

DEFAULT_DB_PATH = "/tmp/khasi_gpt.db" if os.getenv("VERCEL") == "1" else "data/khasi_gpt.db"
DB_PATH = Path(os.getenv("KHASIGPT_DB", DEFAULT_DB_PATH))
if not DB_PATH.is_absolute():
    DB_PATH = ROOT / DB_PATH

NVIDIA_BASE_URL = os.getenv(
    "NVIDIA_BASE_URL", "https://integrate.api.nvidia.com/v1"
).rstrip("/")
DEFAULT_MODEL = os.getenv(
    "DEFAULT_MODEL", "nvidia/nemotron-3.5-lightning-30b-a3b"
)


def get_nvidia_api_key() -> str:
    """Return the configured NVIDIA key without exposing it in logs or responses."""
    return os.getenv("NVIDIA_API_KEY", "").strip()


def get_available_models() -> list[str]:
    """Return the optional administrator model allowlist."""
    return [item.strip() for item in os.getenv("AVAILABLE_MODELS", "").split(",") if item.strip()]


def get_temperature() -> float:
    return float(os.getenv("TEMPERATURE", "0.3"))


def get_max_output_tokens() -> int:
    return int(os.getenv("MAX_OUTPUT_TOKENS", "1800"))
