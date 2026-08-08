"""Environment-level configuration.

Only infrastructure settings live here (env vars). All *strategy* parameters are
stored in the database (`app_settings`) and edited from the dashboard — never
hardcoded. See app/core/defaults.py for the seeded defaults.
"""
from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

# Resolve .env from repo root (parent of backend/) and from CWD so local
# startup works whether uvicorn is launched from backend/ or the repo root.
_REPO_ROOT = Path(__file__).resolve().parents[3]
_ENV_FILES = (
    str(_REPO_ROOT / ".env"),
    ".env",
)


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=_ENV_FILES,
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "Gold Futures Signal Platform"
    environment: str = "development"  # development | production
    # PAPER is the only supported runtime mode in v1 besides BACKTEST/LIVE_RESEARCH.
    # There is intentionally NO order-execution mode.
    run_mode: str = "PAPER"  # LIVE_RESEARCH | PAPER | BACKTEST

    database_url: str = "sqlite+aiosqlite:///./goldsignals.db"
    redis_url: str = "redis://localhost:6379/0"

    # Master key for encrypting API credentials at rest (Fernet, urlsafe base64,
    # 32 bytes). Generate with:
    #   python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
    app_secret_key: str = ""

    cors_origins: str = "http://localhost:3000"

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
