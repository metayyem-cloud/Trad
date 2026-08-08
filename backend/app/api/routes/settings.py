from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.schemas.settings import SettingOut, SettingUpdate
from app.services import settings_service

router = APIRouter(prefix="/settings", tags=["settings"])


def _to_out(setting) -> SettingOut:
    return SettingOut(
        key=setting.key,
        category=setting.category,
        value=setting.value["v"],
        description=setting.description,
    )


@router.get("", response_model=list[SettingOut])
async def list_settings(db: AsyncSession = Depends(get_db)) -> list[SettingOut]:
    return [_to_out(s) for s in await settings_service.get_all_settings(db)]


@router.put("/{key}", response_model=SettingOut)
async def update_setting(key: str, body: SettingUpdate, db: AsyncSession = Depends(get_db)) -> SettingOut:
    try:
        setting = await settings_service.update_setting(db, key, body.value)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return _to_out(setting)
