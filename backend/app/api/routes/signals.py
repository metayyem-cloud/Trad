"""Read-only journal endpoints. Signal generation arrives in Phase 5;
these already power the dashboard's Overview / Signal History pages."""
from datetime import date

from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.models.signals import RejectedSetup, Signal

router = APIRouter(prefix="/signals", tags=["signals"])


@router.get("")
async def list_signals(
    status: str | None = None,
    limit: int = 100,
    db: AsyncSession = Depends(get_db),
) -> list[dict]:
    query = select(Signal).order_by(Signal.timestamp.desc()).limit(min(limit, 500))
    if status:
        query = query.where(Signal.status == status)
    rows = (await db.execute(query)).scalars()
    return [
        {
            "signal_id": s.signal_id,
            "timestamp": s.timestamp,
            "contract": s.contract,
            "direction": s.direction,
            "entry": s.entry,
            "sl": s.sl,
            "tp1": s.tp1,
            "tp2": s.tp2,
            "rr": s.rr,
            "setup_score": s.setup_score,
            "ai_confidence": s.ai_confidence,
            "status": s.status,
            "result": s.result,
            "r_multiple": s.r_multiple,
            "session": s.session,
            "entry_type": s.entry_type,
        }
        for s in rows
    ]


@router.get("/stats")
async def signal_stats(db: AsyncSession = Depends(get_db)) -> dict:
    total = (await db.execute(select(func.count()).select_from(Signal))).scalar() or 0
    rejected = (await db.execute(select(func.count()).select_from(RejectedSetup))).scalar() or 0
    today = (
        await db.execute(
            select(func.count()).select_from(Signal).where(func.date(Signal.timestamp) == date.today())
        )
    ).scalar() or 0
    return {"signals_total": total, "signals_today": today, "rejected_setups_total": rejected}
