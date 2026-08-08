"""OpenAI implementation of AIProvider.

Phase 1: only `test_connection` is implemented. Setup analysis / reviews land
in Phase 9. Model IDs are read from settings at call time — never hardcoded.
"""
from typing import Any

import httpx

from app.services.ai.base import AIProvider, AIReview

_API_BASE = "https://api.openai.com/v1"


class OpenAIProvider(AIProvider):
    name = "openai"

    def __init__(self, api_key: str) -> None:
        self._api_key = api_key

    def _headers(self) -> dict[str, str]:
        return {"Authorization": f"Bearer {self._api_key}"}

    async def test_connection(self, model_id: str) -> tuple[bool, str]:
        try:
            async with httpx.AsyncClient(timeout=15) as client:
                resp = await client.get(f"{_API_BASE}/models/{model_id}", headers=self._headers())
            if resp.status_code == 200:
                return True, f"Connected. Model '{model_id}' is available."
            if resp.status_code == 404:
                return False, f"API key works but model '{model_id}' was not found."
            if resp.status_code == 401:
                return False, "Invalid API key."
            return False, f"HTTP {resp.status_code}: {resp.text[:200]}"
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
