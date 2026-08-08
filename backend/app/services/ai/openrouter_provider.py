"""OpenRouter implementation of AIProvider.

OpenRouter exposes an OpenAI-compatible API. Model IDs look like
`openai/o3`, `anthropic/claude-sonnet-4`, etc. and are selected from the
dashboard (`ai.model_id`) — never hardcoded in strategy code.

Phase 1: only `test_connection` is implemented. Setup analysis lands in Phase 9.
"""
from typing import Any

import httpx

from app.services.ai.base import AIProvider, AIReview

_API_BASE = "https://openrouter.ai/api/v1"


class OpenRouterProvider(AIProvider):
    name = "openrouter"

    def __init__(self, api_key: str) -> None:
        self._api_key = api_key

    def _headers(self) -> dict[str, str]:
        return {
            "Authorization": f"Bearer {self._api_key}",
            "HTTP-Referer": "http://localhost:3000",
            "X-Title": "Gold Futures Signal Platform",
        }

    async def test_connection(self, model_id: str) -> tuple[bool, str]:
        try:
            async with httpx.AsyncClient(timeout=20) as client:
                resp = await client.get(f"{_API_BASE}/models", headers=self._headers())
            if resp.status_code == 401:
                return False, "Invalid OpenRouter API key."
            if resp.status_code != 200:
                return False, f"HTTP {resp.status_code}: {resp.text[:200]}"

            payload = resp.json()
            models = payload.get("data") or []
            ids = {m.get("id") for m in models if isinstance(m, dict)}
            if model_id and model_id in ids:
                return True, f"Connected. Model '{model_id}' is available on OpenRouter."
            if model_id:
                return True, (
                    f"Connected to OpenRouter ({len(ids)} models), "
                    f"but '{model_id}' was not found — update ai.model_id in Settings."
                )
            return True, f"Connected to OpenRouter ({len(ids)} models available)."
        except httpx.HTTPError as exc:
            return False, f"Connection error: {exc}"

    # ---- Phase 9 ----
    async def analyze_setup(self, setup_json: dict[str, Any], model_id: str) -> AIReview:
        raise NotImplementedError("Phase 9")

    async def explain_signal(self, signal_json: dict[str, Any], model_id: str) -> str:
        raise NotImplementedError("Phase 9")

    async def review_trade(self, trade_json: dict[str, Any], model_id: str) -> dict[str, Any]:
        raise NotImplementedError("Phase 9")

    async def daily_review(self, day_json: dict[str, Any], model_id: str) -> dict[str, Any]:
        raise NotImplementedError("Phase 9")

    async def detect_anomalies(self, context_json: dict[str, Any], model_id: str) -> list[str]:
        raise NotImplementedError("Phase 9")
