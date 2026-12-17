"""Live prices from Novita's /models endpoint, so cost lines are never hardcoded."""
from functools import lru_cache

import httpx

from . import config

# Novita Agent Sandbox compute, per second (docs.novita.ai/guides/sandbox-pricing)
VCPU_PER_S = 0.0000098
GIB_PER_S = 0.0000032


@lru_cache
def _models() -> dict:
    r = httpx.get(f"{config.NOVITA_BASE_URL}/v1/models",
                  headers={"Authorization": f"Bearer {config.NOVITA_API_KEY}"}, timeout=30)
    r.raise_for_status()
    return {m["id"]: m for m in r.json()["data"]}


def model_prices(model_id: str) -> tuple[float, float, float]:
    """(input, output, cache_read) USD per million tokens."""
    p = _models()[model_id]["pricing"]
    get = lambda k: float(p.get(k, {}).get("price_per_m_decimal", 0) or 0)
    return get("prompt"), get("completion"), get("input_cache_read")


def llm_cost(model_id: str, usage: dict) -> float:
    i, o, c = model_prices(model_id)
    cached = usage.get("cacheReadInputTokens", 0)
    fresh = max(usage.get("inputTokens", 0) - cached, 0)
    return (fresh * i + cached * c + usage.get("outputTokens", 0) * o) / 1_000_000


def sandbox_cost(seconds: float, vcpu: int = 2, gib: int = 2) -> float:
    return seconds * (vcpu * VCPU_PER_S + gib * GIB_PER_S)
