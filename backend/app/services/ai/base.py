"""AIProvider abstraction (spec §23).

The AI layer is ADVISORY ONLY. It never computes SL / TP / position size / RR
/ tick values and never executes anything. Input is structured JSON built by
the deterministic engines; output is strict JSON:

    {
      "decision": "APPROVE" | "REJECT" | "WATCH",
      "confidence": 0-100,
      "reason": "...",
      "warnings": [...],
      "market_condition": "TREND" | "RANGE" | "HIGH_VOLATILITY" | "UNCLEAR"
    }

Unstructured text is never fed back into the Strategy Engine.
"""
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any


@dataclass
class AIReview:
    decision: str  # APPROVE | REJECT | WATCH
    confidence: int  # 0-100
    reason: str
    warnings: list[str] = field(default_factory=list)
    market_condition: str = "UNCLEAR"  # TREND | RANGE | HIGH_VOLATILITY | UNCLEAR
    raw_response: dict[str, Any] | None = None


class AIProvider(ABC):
    name: str = "abstract"

    @abstractmethod
    async def analyze_setup(self, setup_json: dict[str, Any], model_id: str) -> AIReview: ...

    @abstractmethod
    async def explain_signal(self, signal_json: dict[str, Any], model_id: str) -> str: ...

    @abstractmethod
    async def review_trade(self, trade_json: dict[str, Any], model_id: str) -> dict[str, Any]: ...

    @abstractmethod
    async def daily_review(self, day_json: dict[str, Any], model_id: str) -> dict[str, Any]: ...

    @abstractmethod
    async def detect_anomalies(self, context_json: dict[str, Any], model_id: str) -> list[str]: ...

    @abstractmethod
    async def test_connection(self, model_id: str) -> tuple[bool, str]: ...
