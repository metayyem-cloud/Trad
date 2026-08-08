import uuid
from datetime import date, datetime

from sqlalchemy import JSON, Date, DateTime, Float, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, TimestampMixin, utcnow


def _new_id() -> str:
    return uuid.uuid4().hex


class Signal(Base, TimestampMixin):
    """Trade journal — one row per emitted signal (spec §28)."""

    __tablename__ = "signals"

    signal_id: Mapped[str] = mapped_column(String(32), primary_key=True, default=_new_id)
    timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, index=True)
    symbol: Mapped[str] = mapped_column(String(16), default="GC")
    contract: Mapped[str] = mapped_column(String(32), index=True)
    direction: Mapped[str] = mapped_column(String(4))  # BUY | SELL

    entry: Mapped[float] = mapped_column(Float)
    sl: Mapped[float] = mapped_column(Float)
    tp1: Mapped[float] = mapped_column(Float)
    tp2: Mapped[float | None] = mapped_column(Float, nullable=True)
    risk_percent: Mapped[float] = mapped_column(Float)
    rr: Mapped[float] = mapped_column(Float)
    suggested_contracts: Mapped[float | None] = mapped_column(Float, nullable=True)

    setup_score: Mapped[int | None] = mapped_column(Integer, nullable=True)  # 0-100
    ai_confidence: Mapped[int | None] = mapped_column(Integer, nullable=True)  # 0-100
    ai_decision: Mapped[str | None] = mapped_column(String(16), nullable=True)  # APPROVE | REJECT | WATCH
    ai_payload: Mapped[dict | None] = mapped_column(JSON, nullable=True)  # full AI input/output for auditability

    htf_bias: Mapped[str | None] = mapped_column(String(32), nullable=True)
    zone_type: Mapped[str | None] = mapped_column(String(32), nullable=True)
    sweep_level: Mapped[str | None] = mapped_column(String(32), nullable=True)  # e.g. PDL, PWH, H1_SWING
    sweep_type: Mapped[str | None] = mapped_column(String(16), nullable=True)  # SINGLE | DOUBLE
    mss_level: Mapped[float | None] = mapped_column(Float, nullable=True)
    entry_type: Mapped[str | None] = mapped_column(String(16), nullable=True)  # RETEST | DISPLACEMENT
    session: Mapped[str | None] = mapped_column(String(16), nullable=True)
    news_status: Mapped[str | None] = mapped_column(String(32), nullable=True)

    status: Mapped[str] = mapped_column(String(16), default="ACTIVE", index=True)
    # ACTIVE | TRIGGERED | CLOSED | EXPIRED | INVALIDATED
    user_decision: Mapped[str | None] = mapped_column(String(16), nullable=True)
    # TAKEN | SKIPPED | INVALIDATED | MANUAL_RESULT
    result: Mapped[str | None] = mapped_column(String(24), nullable=True, index=True)
    # LOSS | PARTIAL_WIN | FULL_WIN | EXPIRED | TP1_HIT_THEN_SL
    exit_price: Mapped[float | None] = mapped_column(Float, nullable=True)
    exit_time: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    r_multiple: Mapped[float | None] = mapped_column(Float, nullable=True)
    notes: Mapped[str] = mapped_column(Text, default="")
    screenshot_path: Mapped[str | None] = mapped_column(String(256), nullable=True)

    run_mode: Mapped[str] = mapped_column(String(16), default="PAPER")  # LIVE_RESEARCH | PAPER | BACKTEST
    context_snapshot: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    # Full deterministic strategy-engine context at signal time — makes every
    # signal reproducible/auditable ("why did the system send this signal?").


class RejectedSetup(Base, TimestampMixin):
    """Every setup the engine evaluated and rejected, with a machine-readable
    reason code (spec §39). Essential for future optimization."""

    __tablename__ = "rejected_setups"

    id: Mapped[str] = mapped_column(String(32), primary_key=True, default=_new_id)
    timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, index=True)
    contract: Mapped[str | None] = mapped_column(String(32), nullable=True)
    direction: Mapped[str | None] = mapped_column(String(4), nullable=True)
    reason_code: Mapped[str] = mapped_column(String(32), index=True)
    # NO_SWEEP | NO_MSS | BAD_RR | NEWS_BLACKOUT | OUTSIDE_SESSION | DATA_ERROR
    # | CHASING | NO_VALID_ZONE | HTF_CONFLICT | FALSE_SWEEP | AI_REJECT | ...
    detail: Mapped[str] = mapped_column(Text, default="")
    context_snapshot: Mapped[dict | None] = mapped_column(JSON, nullable=True)


class DailyReview(Base, TimestampMixin):
    __tablename__ = "daily_reviews"

    review_date: Mapped[date] = mapped_column(Date, primary_key=True)
    signals_count: Mapped[int] = mapped_column(Integer, default=0)
    taken: Mapped[int] = mapped_column(Integer, default=0)
    skipped: Mapped[int] = mapped_column(Integer, default=0)
    wins: Mapped[int] = mapped_column(Integer, default=0)
    losses: Mapped[int] = mapped_column(Integer, default=0)
    expired: Mapped[int] = mapped_column(Integer, default=0)
    tp1_hits: Mapped[int] = mapped_column(Integer, default=0)
    net_r: Mapped[float] = mapped_column(Float, default=0.0)
    win_rate: Mapped[float | None] = mapped_column(Float, nullable=True)
    average_r: Mapped[float | None] = mapped_column(Float, nullable=True)
    best_setup: Mapped[str] = mapped_column(Text, default="")
    worst_setup: Mapped[str] = mapped_column(Text, default="")
    ai_review: Mapped[dict | None] = mapped_column(JSON, nullable=True)


class DataQualityEvent(Base, TimestampMixin):
    """Data quality monitoring (spec §34). Any OPEN blocking event gates the
    signal pipeline: NO SIGNAL until resolved."""

    __tablename__ = "data_quality_events"

    id: Mapped[str] = mapped_column(String(32), primary_key=True, default=_new_id)
    timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, index=True)
    event_type: Mapped[str] = mapped_column(String(32), index=True)
    # MISSING_BARS | DUPLICATE_BARS | TIMESTAMP_GAP | STALE_DATA
    # | PROVIDER_DISCONNECT | ROLLOVER | INCORRECT_SESSION | INVALID_OHLC
    severity: Mapped[str] = mapped_column(String(16), default="WARNING")  # WARNING | BLOCKING
    detail: Mapped[str] = mapped_column(Text, default="")
    resolved: Mapped[str] = mapped_column(String(8), default="OPEN", index=True)  # OPEN | RESOLVED
