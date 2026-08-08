from datetime import datetime

from sqlalchemy import JSON, Boolean, DateTime, Float, String
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, TimestampMixin


class Instrument(Base, TimestampMixin):
    """Futures contract specification. Populated from provider reference data —
    tick size / tick value / multiplier are never assumed."""

    __tablename__ = "instruments"

    contract: Mapped[str] = mapped_column(String(32), primary_key=True)  # e.g. GCZ6
    exchange: Mapped[str] = mapped_column(String(32), default="COMEX")
    symbol_root: Mapped[str] = mapped_column(String(16), default="GC", index=True)
    description: Mapped[str] = mapped_column(String(128), default="Gold Futures")
    expiration: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    tick_size: Mapped[float | None] = mapped_column(Float, nullable=True)
    tick_value: Mapped[float | None] = mapped_column(Float, nullable=True)
    contract_multiplier: Mapped[float | None] = mapped_column(Float, nullable=True)
    currency: Mapped[str] = mapped_column(String(8), default="USD")
    trading_hours: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    is_front_month: Mapped[bool] = mapped_column(Boolean, default=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

# Bars/ticks tables are added in Phase 2 together with the market data engine,
# so the schema can match the chosen provider's fields exactly
# (exchange, symbol, contract, expiration, timestamp, price, bid, ask, volume,
# trades, market depth).
