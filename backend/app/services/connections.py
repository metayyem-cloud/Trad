"""TEST CONNECTION logic for the API Connections dashboard page.

Reads the encrypted credential, calls the provider's test endpoint, and
updates status / last_success_at / last_error on the credential row.
"""
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.base import utcnow
from app.models.settings import ApiCredential
from app.services.ai.openai_provider import OpenAIProvider
from app.services.ai.openrouter_provider import OpenRouterProvider
from app.services.market_data.databento_provider import DatabentoProvider
from app.services.settings_service import get_credential_plaintext, get_setting_value
from app.services.telegram.service import TelegramService


async def _record(db: AsyncSession, names: list[str], ok: bool, message: str) -> None:
    for name in names:
        cred = await db.get(ApiCredential, name)
        if cred is None:
            continue
        cred.status = "CONNECTED" if ok else "DISCONNECTED"
        cred.last_error = "" if ok else message
        if ok:
            cred.last_success_at = utcnow()
    await db.commit()


async def test_provider(db: AsyncSession, provider: str) -> tuple[bool, str]:
    if provider == "openrouter":
        key = await get_credential_plaintext(db, "OPENROUTER_API_KEY")
        if not key:
            return False, "OPENROUTER_API_KEY is not configured."
        model_id = await get_setting_value(db, "ai.model_id")
        ok, msg = await OpenRouterProvider(key).test_connection(model_id)
        await _record(db, ["OPENROUTER_API_KEY"], ok, msg)
        return ok, msg

    if provider == "openai":
        key = await get_credential_plaintext(db, "OPENAI_API_KEY")
        if not key:
            return False, "OPENAI_API_KEY is not configured."
        model_id = await get_setting_value(db, "ai.model_id")
        # Direct OpenAI expects bare model ids (o3), not openrouter-style (openai/o3).
        bare = model_id.split("/", 1)[-1] if isinstance(model_id, str) else model_id
        ok, msg = await OpenAIProvider(key).test_connection(bare)
        await _record(db, ["OPENAI_API_KEY"], ok, msg)
        return ok, msg

    if provider == "databento":
        key = await get_credential_plaintext(db, "DATABENTO_API_KEY")
        if not key:
            return False, "DATABENTO_API_KEY is not configured."
        dataset = await get_setting_value(db, "data.dataset")
        ok, msg = await DatabentoProvider(key, dataset).test_connection()
        await _record(db, ["DATABENTO_API_KEY"], ok, msg)
        return ok, msg

    if provider == "telegram":
        token = await get_credential_plaintext(db, "TELEGRAM_BOT_TOKEN")
        if not token:
            return False, "TELEGRAM_BOT_TOKEN is not configured."
        chat_id = await get_credential_plaintext(db, "TELEGRAM_CHAT_ID")
        ok, msg = await TelegramService(token, chat_id).test_connection()
        await _record(db, ["TELEGRAM_BOT_TOKEN", "TELEGRAM_CHAT_ID"], ok, msg)
        return ok, msg

    if provider == "news":
        key = await get_credential_plaintext(db, "NEWS_API_KEY")
        if not key:
            return False, "NEWS_API_KEY is not configured."
        # Concrete news provider is selected in a later phase.
        await _record(db, ["NEWS_API_KEY"], True, "")
        return True, "Key stored. Provider integration arrives with the news filter phase."

    if provider == "database":
        try:
            await db.execute(text("SELECT 1"))
            return True, "Database reachable."
        except Exception as exc:  # noqa: BLE001 — surfaced to the dashboard
            return False, f"Database error: {exc}"

    return False, f"Unknown provider: {provider}"
