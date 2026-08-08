# Gold Futures Signal & Research Platform

Institutional-style research and signal platform for **COMEX Gold Futures (GC)**.
Analyzes market structure (Liquidity Sweep + MSS/CHoCH + FVG/Order Block) on
Daily/H4/H1/M15/M5, generates Buy/Sell signals, delivers them to Telegram,
journals every decision, tracks results, and produces daily reviews.

> **SAFETY:** This system NEVER executes trades. There is no order-execution
> code in this repository. All trades are entered manually by the user.
> Default mode: `PAPER`.

See [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) and
[`docs/IMPLEMENTATION_PLAN.md`](docs/IMPLEMENTATION_PLAN.md).

## Current status — Phase 1 complete

- Monorepo skeleton (FastAPI backend, Next.js dashboard, Docker Compose)
- Database schema: settings, encrypted credentials, contract specs, full signal journal, rejected setups, daily reviews, data-quality events
- Dashboard: Overview, Settings (all strategy parameters editable), API Connections (save keys + TEST CONNECTION)
- Encrypted secret storage (Fernet); keys never leave the backend
- Provider abstractions: `MarketDataProvider`, `AIProvider`, `NewsProvider`
- Unit tests for secrets, settings service, and API

## Quick start (Docker — recommended)

```bash
# 1. Create .env with the encryption key
cp .env.example .env
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
#    → paste the output into .env as APP_SECRET_KEY=...

# 2. Start everything
docker compose up --build
```

- Dashboard: http://localhost:3000
- API docs: http://localhost:8000/docs

Then open **API Connections** in the dashboard and enter your keys
(OpenAI, Databento, Telegram bot token + chat id) and press **TEST CONNECTION**.

## Local development (Windows / without Docker)

> **Note:** If the project folder path contains Arabic (or other non-ASCII) characters,
> set `PYTHONUTF8=1` before installing packages or running Python. Ready-made scripts
> under `scripts/` handle this for you.

```powershell
# One-time setup
python -m venv .venv
$env:PYTHONUTF8 = "1"
$env:PIP_PROGRESS_BAR = "off"
.\.venv\Scripts\python.exe -m pip install --progress-bar off -r backend\requirements-dev.txt

# Create .env (or copy .env.example) with APP_SECRET_KEY
# Generate: python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"

# Terminal 1 — backend
.\scripts\start-backend.ps1

# Terminal 2 — frontend
.\scripts\start-frontend.ps1
```

- Dashboard: http://localhost:3000
- API: http://localhost:8000/docs

By default the backend uses SQLite (`backend/goldsignals.db`) locally and PostgreSQL in Docker.

## Tests

```powershell
.\scripts\run-tests.ps1
```

## Repository layout

```
backend/app/
  api/routes/        # health, settings, credentials, signals
  core/              # config, database, secrets (Fernet), defaults
  models/            # SQLAlchemy models
  schemas/           # Pydantic schemas
  services/
    market_data/     # MarketDataProvider interface + Databento (Phase 2)
    ai/              # AIProvider interface + OpenAI (Phase 9)
    news/            # NewsProvider interface
    telegram/        # Telegram Bot API service
frontend/            # Next.js dashboard
tests/               # pytest suite
docs/                # architecture + implementation plan
```
