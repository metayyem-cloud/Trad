"""Read/write access to dashboard-editable settings and encrypted credentials."""
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.defaults import DEFAULT_SETTINGS
from app.core.secrets import SecretCipher, mask_secret
from app.models.settings import ApiCredential, AppSetting

_CREDENTIAL_PROVIDERS = {
    "OPENROUTER_API_KEY": "openrouter",
    "OPENAI_API_KEY": "openai",  # optional alternate provider
    "DATABENTO_API_KEY": "databento",
    "TELEGRAM_BOT_TOKEN": "telegram",
    "TELEGRAM_CHAT_ID": "telegram",
    "NEWS_API_KEY": "news",
}


# One-time migrations for stock defaults that changed between releases.
# Only applied when the stored value still equals the *previous* stock default,
# so intentional user edits are preserved.
_STOCK_DEFAULT_MIGRATIONS: dict[str, tuple[Any, Any]] = {
    "ai.provider": ("openai", "openrouter"),
    "ai.model_id": ("o3", "openai/o3"),
    "ai.review_model_id": ("o3", "openai/o3"),
}


async def seed_default_settings(db: AsyncSession) -> None:
    """Insert missing defaults; never overwrites user-edited values."""
    result = await db.execute(select(AppSetting))
    rows = list(result.scalars())
    existing = {s.key: s for s in rows}
    for key, (category, value, description) in DEFAULT_SETTINGS.items():
        if key not in existing:
            db.add(AppSetting(key=key, category=category, value={"v": value}, description=description))
        else:
            setting = existing[key]
            # Keep descriptions in sync with defaults.py
            setting.description = description
            if key in _STOCK_DEFAULT_MIGRATIONS:
                old_default, new_default = _STOCK_DEFAULT_MIGRATIONS[key]
                if setting.value.get("v") == old_default:
                    setting.value = {"v": new_default}
    await db.commit()


async def get_all_settings(db: AsyncSession) -> list[AppSetting]:
    result = await db.execute(select(AppSetting).order_by(AppSetting.category, AppSetting.key))
    return list(result.scalars())


async def get_setting_value(db: AsyncSession, key: str) -> Any:
    setting = await db.get(AppSetting, key)
    if setting is None:
        raise KeyError(f"Unknown setting: {key}")
    return setting.value["v"]


async def update_setting(db: AsyncSession, key: str, value: Any) -> AppSetting:
    setting = await db.get(AppSetting, key)
    if setting is None:
        raise KeyError(f"Unknown setting: {key}")
    setting.value = {"v": value}
    await db.commit()
    await db.refresh(setting)
    return setting


# ---- Credentials ----

async def upsert_credential(db: AsyncSession, name: str, plaintext: str) -> ApiCredential:
    if name not in _CREDENTIAL_PROVIDERS:
        raise KeyError(f"Unknown credential name: {name}")
    cipher = SecretCipher()
    cred = await db.get(ApiCredential, name)
    if cred is None:
        cred = ApiCredential(name=name, provider=_CREDENTIAL_PROVIDERS[name], encrypted_value="")
        db.add(cred)
    cred.encrypted_value = cipher.encrypt(plaintext)
    cred.masked_preview = mask_secret(plaintext)
    cred.status = "UNTESTED"
    cred.last_error = ""
    await db.commit()
    await db.refresh(cred)
    return cred


async def get_credentials(db: AsyncSession) -> list[ApiCredential]:
    result = await db.execute(select(ApiCredential).order_by(ApiCredential.provider))
    return list(result.scalars())


async def get_credential_plaintext(db: AsyncSession, name: str) -> str | None:
    """Backend-internal only. Never expose through the API."""
    cred = await db.get(ApiCredential, name)
    if cred is None or not cred.encrypted_value:
        return None
    return SecretCipher().decrypt(cred.encrypted_value)
