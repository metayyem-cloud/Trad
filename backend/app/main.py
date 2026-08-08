"""Gold Futures Signal & Research Platform — API entrypoint.

SAFETY: This system analyzes and signals only. There is no order-execution
code anywhere in this codebase (no place_order / submit_order / cancel_order).
Trades are entered manually by the user.
"""
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import credentials, health, settings as settings_routes, signals
from app.core.config import get_settings
from app.core.database import SessionLocal, engine
from app.core.logging import setup_logging
from app.models import Base
from app.services.settings_service import seed_default_settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    setup_logging()
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    async with SessionLocal() as db:
        await seed_default_settings(db)
    yield
    await engine.dispose()


app = FastAPI(title=get_settings().app_name, version="0.1.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=get_settings().cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router, prefix="/api")
app.include_router(settings_routes.router, prefix="/api")
app.include_router(credentials.router, prefix="/api")
app.include_router(signals.router, prefix="/api")
