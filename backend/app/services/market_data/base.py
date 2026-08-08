"""MarketDataProvider abstraction (spec §3).

The platform must never depend on a specific vendor. Databento is the first
implementation (Phase 2); CME Direct, Tradovate, Rithmic, Interactive Brokers
or others can be added by implementing this interface.

All prices flowing through this interface are FUTURES data (COMEX GC).
CFD prices (XAUUSD) must never be routed through analysis.
"""
from abc import ABC, abstractmethod
from collections.abc import AsyncIterator, Callable
from dataclasses import dataclass
from datetime import datetime
from typing import Any


@dataclass(frozen=True)
class Bar:
    timestamp: datetime
    open: float
    high: float
    low: float
    close: float
    volume: float
    contract: str
    timeframe: str  # D | H4 | H1 | M15 | M5


@dataclass(frozen=True)
class Quote:
    timestamp: datetime
    bid: float
    ask: float
    bid_size: float
    ask_size: float
    contract: str


@dataclass(frozen=True)
class Trade:
    timestamp: datetime
    price: float
    size: float
    aggressor_side: str | None  # BUY | SELL | None if unknown
    contract: str


@dataclass(frozen=True)
class InstrumentDefinition:
    contract: str
    exchange: str
    symbol_root: str
    expiration: datetime | None
    tick_size: float
    tick_value: float
    contract_multiplier: float
    currency: str
    trading_hours: dict[str, Any] | None


class MarketDataProvider(ABC):
    """Vendor-neutral futures market data interface."""

    name: str = "abstract"

    @abstractmethod
    async def get_historical_bars(
        self, contract: str, timeframe: str, start: datetime, end: datetime
    ) -> list[Bar]: ...

    @abstractmethod
    async def subscribe_realtime(
        self, contract: str, on_bar: Callable[[Bar], Any], on_quote: Callable[[Quote], Any]
    ) -> None: ...

    @abstractmethod
    async def get_trades(self, contract: str, start: datetime, end: datetime) -> list[Trade]: ...

    @abstractmethod
    async def get_quotes(self, contract: str, start: datetime, end: datetime) -> list[Quote]: ...

    @abstractmethod
    async def get_order_book(self, contract: str) -> dict[str, Any] | None:
        """Market depth if the vendor supports it; None otherwise.
        Order-flow features are OPTIONAL — the strategy must work without them."""

    @abstractmethod
    async def get_instrument_definition(self, contract: str) -> InstrumentDefinition: ...

    @abstractmethod
    async def get_front_month_contract(self, symbol_root: str = "GC") -> str: ...

    @abstractmethod
    async def get_trading_session(self, contract: str, at: datetime) -> str:
        """Return session name (ASIA | LONDON | NEW_YORK | CLOSED) at a time."""

    @abstractmethod
    async def test_connection(self) -> tuple[bool, str]: ...
