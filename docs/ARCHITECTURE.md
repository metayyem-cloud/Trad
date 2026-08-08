# Gold Futures Signal & Research Platform — Architecture

## Purpose

Institutional-style research and signal platform for **COMEX Gold Futures (GC)** only.
The system analyzes market structure (Liquidity Sweep + MSS/CHoCH + FVG/Order Block),
generates Buy/Sell signals, sends them to Telegram, journals every decision, tracks
results, and produces daily reviews. **It never executes orders.**

## Core Principle

The **Strategy Engine is deterministic**. AI is an advisory layer only:
context interpretation, setup quality classification, conflict detection, signal
explanation, and post-trade analysis. AI can never modify Entry / SL / TP / position
size produced by the rules engine. Any AI decision is journaled with its full
input/output JSON so every signal can answer *"why was this sent?"*.

## Modules

| Module | Responsibility | Location |
|---|---|---|
| A. Market Data Engine | Provider abstraction, historical + realtime futures data, candle building, contract rollover | `backend/app/services/market_data/` |
| B. Market Structure Engine | Swings (HH/HL/LH/LL), BOS, MSS, CHoCH — deterministic, configurable, no lookahead | `backend/app/services/market_structure/` |
| C. Strategy / Signal Engine | HTF bias, zones, sweep, MSS, entry modes (Retest / Displacement) | `backend/app/services/strategy/` |
| D. Risk Engine | SL (sweep extreme + ATR buffer), logical TP targets, RR, position sizing from real contract specs | `backend/app/services/risk/` |
| E. AI Analysis Layer | `AIProvider` abstraction (OpenRouter first; OpenAI optional), structured JSON in/out only | `backend/app/services/ai/` |
| F. Signal Validation Layer | Pipeline: Strategy → Risk → News → Session → AI → Final Validator | `backend/app/services/strategy/validator.py` |
| G. Telegram Notification | Bot API, formatted signals, action buttons (TAKEN/SKIPPED/…) — buttons only journal decisions | `backend/app/services/telegram/` |
| H. Trade Journal | Every signal + every rejected setup with reason code | `backend/app/services/journal/` |
| I. Backtesting Engine | Event-driven, no lookahead, commissions/slippage/rollover | `backend/app/services/backtest/` |
| J. Daily Review Engine | End-of-session report + AI review | `backend/app/services/analytics/` |
| K. Dashboard | Next.js + TypeScript, 13 pages | `frontend/` |
| L. Configuration / API Management | DB-backed settings, encrypted secret storage, connection tests | `backend/app/core/`, `backend/app/api/routes/` |

## Signal Pipeline (final product)

```
MARKET DATA → HTF ANALYSIS → LIQUIDITY/ZONES → SWEEP → MSS → ENTRY ENGINE
→ RISK ENGINE → NEWS FILTER → SESSION FILTER → AI REVIEW → FINAL VALIDATION
→ TELEGRAM SIGNAL → MANUAL TRADE → RESULT TRACKING → DAILY REVIEW → ANALYTICS
```

Mandatory conditions (Balanced mode): valid HTF context, valid liquidity/zone,
liquidity sweep, M5 MSS. If any mandatory condition fails → **NO SIGNAL**,
regardless of score. Every rejection is stored with a machine-readable reason
(`NO_SWEEP`, `NO_MSS`, `BAD_RR`, `NEWS_BLACKOUT`, `OUTSIDE_SESSION`,
`DATA_ERROR`, `CHASING`, `NO_VALID_ZONE`, `HTF_CONFLICT`, …).

## Technology Stack

- **Backend:** Python 3.11+, FastAPI, SQLAlchemy 2 (async), Pydantic v2
- **Database:** PostgreSQL (asyncpg). SQLite supported for local dev/tests.
- **Cache / realtime:** Redis (pub/sub for live dashboard updates)
- **Jobs:** APScheduler (v1) — session close reports, signal expiry, data quality checks
- **Frontend:** Next.js (App Router) + TypeScript; TradingView Lightweight Charts (Phase 2+)
- **Telegram:** official Bot API via HTTPS
- **Containers:** Docker + Docker Compose (postgres, redis, backend, frontend)

## Data Rules

- Futures data only (COMEX GC). Never mix CFD (XAUUSD) prices into analysis.
- Contract-aware storage: exchange, symbol, contract, expiration on every row.
- Contract specs (tick size, tick value, multiplier, trading hours) come from
  provider reference data — never assumed.
- Data quality monitor gates the pipeline: missing/duplicate bars, gaps, stale
  data, disconnects, invalid OHLC → **NO SIGNAL**.

## Secrets & Security

- API keys are stored **encrypted at rest** (Fernet/AES) in the `api_credentials`
  table. The encryption key comes from the `APP_SECRET_KEY` environment variable.
- The API only ever returns masked previews (`sk-…abc4`), never full secrets.
- The frontend never receives or embeds keys; all provider calls happen backend-side.

## Modes

`LIVE_RESEARCH` / `PAPER` / `BACKTEST`. Default: `PAPER`.
**No order-execution API exists anywhere in v1** — no `place_order`,
`submit_order`, or `cancel_order` functions.

## Configuration

All strategy parameters (risk %, min RR, ATR buffer, swing params, FVG min size,
sweep tolerance, sessions, news blackout, max entry distance, signal expiry,
AI model, thresholds, …) live in the `app_settings` table, editable from the
dashboard, seeded from `backend/app/core/defaults.py`. Nothing strategy-related
is hardcoded.
