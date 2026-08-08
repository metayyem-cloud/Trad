"""NewsProvider abstraction (spec §20).

High-impact events (CPI, NFP, FOMC, Fed Rate Decision, PCE, GDP, Unemployment,
Powell speeches) create configurable blackout windows during which no signal
may be sent. Implementation arrives with the strategy pipeline.
"""
from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class NewsEvent:
    timestamp: datetime
    name: str
    impact: str  # HIGH | MEDIUM | LOW
    currency: str


class NewsProvider(ABC):
    name: str = "abstract"

    @abstractmethod
    async def get_upcoming_events(self, start: datetime, end: datetime) -> list[NewsEvent]: ...

    @abstractmethod
    async def test_connection(self) -> tuple[bool, str]: ...
