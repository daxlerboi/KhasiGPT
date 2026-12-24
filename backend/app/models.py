from __future__ import annotations

import time

import httpx

from .config import (
    DEFAULT_MODEL,
    NVIDIA_BASE_URL,
    get_available_models,
    get_nvidia_api_key,
)

MODEL_CATALOG = [
    ("deepseek-ai", "deepseek-ai/deepseek-v4-flash"),
    ("deepseek-ai", "deepseek-ai/deepseek-v4-flash-0731"),
    ("deepseek-ai", "deepseek-ai/deepseek-v4-pro"),
    ("google", "google/codegemma-7b"),
    ("google", "google/gemma-7b"),
    ("meta", "meta/llama2-70b"),
    ("meta", "meta/llama-3.1-8b-instruct"),
    ("meta", "meta/llama-3.1-70b-instruct"),
    ("meta", "meta/llama-3.2-1b-instruct"),
    ("meta", "meta/llama-3.2-3b-instruct"),
    ("meta", "meta/llama-3.3-70b-instruct"),
    ("microsoft", "microsoft/phi-4-mini-instruct"),
    ("microsoft", "microsoft/phi-4-mini-flash-reasoning"),
    ("minimaxai", "minimaxai/minimax-m2.5"),
    ("minimaxai", "minimaxai/minimax-m2.7"),
    ("mistralai", "mistralai/mistral-nemotron"),
    ("mistralai", "mistralai/mixtral-8x7b-instruct"),
    ("mistralai", "mistralai/mixtral-8x22b-instruct"),
    ("moonshotai", "moonshotai/kimi-k2-instruct"),
    ("moonshotai", "moonshotai/kimi-k2-thinking"),
    ("moonshotai", "moonshotai/kimi-k3"),
    ("nvidia", "nvidia/llama-3.1-nemoguard-8b-content-safety"),
    ("nvidia", "nvidia/llama-3.1-nemoguard-8b-topic-control"),
    ("nvidia", "nvidia/llama-3.1-nemotron-safety-guard-8b-v3"),
    ("nvidia", "nvidia/llama-3.3-nemotron-super-49b-v1"),
    ("nvidia", "nvidia/llama-3.3-nemotron-super-49b-v1.5"),
    ("nvidia", "nvidia/llama-3.1-nemotron-ultra-253b-v1"),
    ("nvidia", "nvidia/nemotron-3-ultra-550b-a55b"),
    ("nvidia", "nvidia/nemotron-3.5-lightning-30b-a3b"),
    ("nvidia", "nvidia/nemotron-3.5-bolt-e4b"),
    ("nvidia", "nvidia/nemotron-3-nano-30b-a3b"),
    ("nvidia", "nvidia/nemotron-3-super-120b-a12b"),
    ("nvidia", "nvidia/nemotron-content-safety-reasoning-4b"),
    ("nvidia", "nvidia/nvidia-nemotron-nano-9b-v2"),
    ("nvidia", "nvidia/riva-translate-4b-instruct-v2"),
    ("nvidia", "nvidia/usdcode"),
    ("openai", "openai/gpt-oss-20b"),
    ("openai", "openai/gpt-oss-120b"),
    ("poolside", "poolside/laguna-xs-2-1"),
    ("qwen", "qwen/qwen2.5-coder-32b-instruct"),
    ("qwen", "qwen/qwen3-next-80b-a3b-instruct"),
    ("qwen", "qwen/qwen3-next-80b-a3b-thinking"),
    ("qwen", "qwen/qwq-32b"),
    ("sarvamai", "sarvamai/sarvam-m"),
    ("stepfun-ai", "stepfun-ai/step-3.5-flash"),
    ("stockmark", "stockmark/stockmark-2-100b-instruct"),
    ("thinking-machines", "thinking-machines/inkling"),
    ("upstage", "upstage/solar-10.7b-instruct"),
    ("z-ai", "z-ai/glm4.7"),
    ("z-ai", "z-ai/glm5.1"),
    ("z-ai", "z-ai/glm-5.2"),
    ("z-ai", "z-ai/glm-5.3"),
    ("z-ai", "z-ai/glm-5.3-flash"),
]
_MODEL_CACHE: list[dict] | None = None
_MODEL_CACHE_AT = 0.0
_MODEL_CACHE_SOURCE = "catalogue"
_MODEL_DISCOVERY_ERROR: str | None = None


def _fallback_models() -> list[dict]:
    return [
        {"id": model_id, "provider": provider,
         "label": model_id.split("/", 1)[-1]}
        for provider, model_id in MODEL_CATALOG
    ]


async def available_models(force_refresh: bool = False) -> list[dict]:
    """Discover NVIDIA-hosted chat models; use the documented catalogue only as a fallback."""
    global _MODEL_CACHE, _MODEL_CACHE_AT, _MODEL_CACHE_SOURCE, _MODEL_DISCOVERY_ERROR
    import time

    if _MODEL_CACHE is not None and not force_refresh and time.time() - _MODEL_CACHE_AT < 300:
        return _MODEL_CACHE

    api_key = get_nvidia_api_key()
    models: list[dict] = []
    _MODEL_DISCOVERY_ERROR = None
    _MODEL_CACHE_SOURCE = "catalogue"

    if api_key:
        try:
            async with httpx.AsyncClient(timeout=httpx.Timeout(4.5, connect=2.0)) as client:
                response = await client.get(
                    f"{NVIDIA_BASE_URL}/models",
                    headers={"Authorization": f"Bearer {api_key}"},
                )
            response.raise_for_status()
            payload = response.json()
            remote_items = payload.get("data", []) if isinstance(payload, dict) else payload
            if isinstance(remote_items, list):
                for item in remote_items:
                    if not isinstance(item, dict):
                        continue
                    model_id = item.get("id") or item.get("name")
                    if not isinstance(model_id, str) or not model_id.strip():
                        continue
                    model_id = model_id.strip()
                    provider = model_id.split("/", 1)[0] if "/" in model_id else (
                        item.get("owned_by") or item.get("provider") or "Other"
                    )
                    models.append({
                        "id": model_id,
                        "provider": str(provider),
                        "label": model_id.split("/", 1)[-1],
                    })
            if models:
                _MODEL_CACHE_SOURCE = "account"
            else:
                _MODEL_DISCOVERY_ERROR = "NVIDIA returned no model IDs from /v1/models."
        except Exception as exc:
            _MODEL_DISCOVERY_ERROR = f"NVIDIA model discovery failed: {str(exc)[:400]}"

    if not models:
        models = _fallback_models()

    # Optional administrator allowlist. Empty means use every discovered/catalogue model.
    configured = get_available_models()
    if configured:
        known = {item["id"]: item for item in models}
        models = [
            known.get(model_id, {
                "id": model_id,
                "provider": model_id.split("/", 1)[0] if "/" in model_id else "Other",
                "label": model_id.split("/", 1)[-1],
            })
            for model_id in configured
        ]
        _MODEL_CACHE_SOURCE = "allowlist"

    seen = set()
    models = [item for item in models if not (item["id"] in seen or seen.add(item["id"]))]
    _MODEL_CACHE = models
    _MODEL_CACHE_AT = time.time()
    return _MODEL_CACHE


def resolved_default_model(models: list[dict]) -> str:
    ids = {item["id"] for item in models}
    if DEFAULT_MODEL in ids:
        return DEFAULT_MODEL
    preferred = "nvidia/nemotron-3.5-lightning-30b-a3b"
    if preferred in ids:
        return preferred
    for candidate in ("openai/gpt-oss-20b", "meta/llama-3.3-70b-instruct"):
        if candidate in ids:
            return candidate
    return models[0]["id"] if models else DEFAULT_MODEL


def model_discovery_status() -> dict:
    """Return diagnostic metadata for the most recent model discovery."""
    return {
        "source": _MODEL_CACHE_SOURCE,
        "discovery_error": _MODEL_DISCOVERY_ERROR,
        "count": len(_MODEL_CACHE or []),
    }
