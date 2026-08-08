# Implementation Plan (Phased)

| Phase | Scope | Status |
|---|---|---|
| 1 | Project skeleton, database schema, dashboard shell, settings, encrypted API secret management, connection tests | ✅ this delivery |
| 2 | `MarketDataProvider` implementation (Databento first), historical bars, realtime stream, contract management & rollover, data quality monitor | pending |
| 3 | Candle aggregation (M5→M15→H1→H4→D), Market Structure Engine (swings, BOS/MSS/CHoCH), liquidity levels (PDH/PDL/PWH/PWL, swing pools) + level ranking | pending |
| 4 | Sweep detection (single/double, false-sweep filter), MSS confirmation, FVG, Order Block detection | pending |
| 5 | Strategy Engine (Buy/Sell setups, entry modes A/B), Risk Engine (SL/TP/RR/position sizing), signal scoring, strategy modes (Conservative/Balanced/Aggressive) | pending |
| 6 | Telegram bot: signal delivery, action buttons, journaling of user decisions | pending |
| 7 | Result Engine (TP/SL/expiry/TP1-then-SL tracking), Trade Journal UI, Daily Review report | pending |
| 8 | Event-driven backtester (no lookahead, costs, rollover, walk-forward) | pending |
| 9 | AI layer: `AIProvider` (OpenAI), setup review, signal explanation, daily AI review, anomaly detection | pending |
| 10 | Analytics dashboards (equity curve, R distribution, breakdowns), optimization, walk-forward validation | pending |

## Phase 1 deliverables (this delivery)

- Monorepo structure: `backend/`, `frontend/`, `tests/`, `docs/`, Docker Compose.
- FastAPI app with async SQLAlchemy, auto table creation on startup, seeded defaults.
- Database models: `app_settings`, `api_credentials`, `instruments` (contract specs),
  `signals` (full journal schema), `rejected_setups`, `daily_reviews`, `data_quality_events`.
- Encrypted secret storage (Fernet, key from `APP_SECRET_KEY` env var), masked API responses.
- Settings API (grouped by category) + credentials API + `TEST CONNECTION` endpoints
  for OpenAI, Databento, Telegram, News provider, Database.
- Provider interfaces (abstract): `MarketDataProvider`, `AIProvider`, `NewsProvider`.
- Next.js dashboard shell with sidebar navigation (13 pages routed, 3 functional:
  Overview, Settings, API Connections).
- Unit tests for secret encryption, settings service, and API health.

## Key defaults chosen (editable later, none blocking)

- Risk: 0.5% default / 1% max; min RR 2.0; max daily loss 2R; max consecutive losses 2.
- Sessions allowed by default: London + New York.
- News blackout: 30 min before / 30 min after high-impact events.
- Mode: PAPER. AI model: `o3` (configurable from dashboard).
- Databento dataset default: `GLBX.MDP3`, symbol `GC` continuous + front month.
