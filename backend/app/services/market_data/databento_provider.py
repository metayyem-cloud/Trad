"""Databento implementation of MarketDataProvider.

Phase 1: only `test_connection` is implemented (used by the API Connections
page). Historical/realtime data ingestion arrives in Phase 2.
"""
from collections.abc import Callable
from datetime import datetime
from typing import Any

import httpx

from app.services.market_data.base import (
    Bar,
    InstrumentDefinition,
    MarketDataProvider,
    Quote,
    Trade,
)


class DatabentoProvider(MarketDataProvider):
    name = "databento"

    def __init__(self, api_key: str, dataset: str = "GLBX.MDP3") -> None:
        self._api_key = api_key
        self._dataset = dataset

    async def test_connection(self) -> tuple[bool, str]:
        try:
            async with httpx.AsyncClient(timeout=10) as client:
                resp = await client.get(
                    "https://hist.databento.com/v0/metadata.list_datasets",
                    auth=(self._api_key, ""),
                )
            if resp.status_code == 200:
                datasets = resp.json()
                if self._dataset in datasets:
                    return True, f"Connected. Dataset {self._dataset} available."
                return True, f"Connected, but dataset {self._dataset} not in account datasets."
            return False, f"HTTP {resp.status_code}: {resp.text[:200]}"
        except httpx.HTTPError as exc:
            return False, f"Connection error: {exc}"

    # ---- Phase 2 ----
    async def get_historical_bars(self, contract: str, timeframe: str, start: datetime, end: datetime) -> list[Bar]:
        raise NotImplementedError("Phase 2")

    async def subscribe_realtime(self, contract: str, on_bar: Callable[[Bar], Any], on_quote: Callable[[Quote], Any]) -> None:
        raise NotImplementedError("Phase 2")

    async def get_trades(self, contract: str, start: datetime, end: datetime) -> list[Trade]:
        raise NotImplementedError("Phase 2")

    async def get_quotes(self, contract: str, start: datetime, end: datetime) -> list[Quote]:
        raise NotImplementedError("Phase 2")

    async def get_order_book(self, contract: str) -> dict[str, Any] | None:
        raise NotImplementedError("Phase 2")

    async def get_instrument_definition(self, contract: str) -> InstrumentDefinition:
        raise NotImplementedError("Phase 2")

    async def get_front_month_contract(self, symbol_root: str = "GC") -> str:
        raise NotImplementedError("Phase 2")

    async def get_trading_session(self, contract: str, at: datetime) -> str:
        raise NotImplementedError("Phase 2")
