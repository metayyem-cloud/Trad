import pytest
import pytest_asyncio
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.core.defaults import DEFAULT_SETTINGS
from app.models import Base
from app.services import settings_service


@pytest_asyncio.fixture
async def db():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    session_factory = async_sessionmaker(engine, expire_on_commit=False)
    async with session_factory() as session:
        yield session
    await engine.dispose()


@pytest.mark.asyncio
async def test_seed_defaults_inserts_all_keys(db):
    await settings_service.seed_default_settings(db)
    settings = await settings_service.get_all_settings(db)
    assert {s.key for s in settings} == set(DEFAULT_SETTINGS.keys())


@pytest.mark.asyncio
async def test_seed_does_not_overwrite_user_edits(db):
    await settings_service.seed_default_settings(db)
    await settings_service.update_setting(db, "risk.default_risk_percent", 0.75)
    await settings_service.seed_default_settings(db)
    assert await settings_service.get_setting_value(db, "risk.default_risk_percent") == 0.75


@pytest.mark.asyncio
async def test_value_types_roundtrip(db):
    await settings_service.seed_default_settings(db)
    assert await settings_service.get_setting_value(db, "risk.min_rr") == 2.0
    assert await settings_service.get_setting_value(db, "sweep.allow_double_sweep") is True
    assert await settings_service.get_setting_value(db, "session.allowed_sessions") == ["LONDON", "NEW_YORK"]
    assert await settings_service.get_setting_value(db, "strategy.mode") == "BALANCED"


@pytest.mark.asyncio
async def test_update_unknown_key_raises(db):
    await settings_service.seed_default_settings(db)
    with pytest.raises(KeyError):
        await settings_service.update_setting(db, "does.not.exist", 1)


@pytest.mark.asyncio
async def test_credential_stored_encrypted_and_masked(db):
    secret = "sk-or-v1-supersecret-9876"
    cred = await settings_service.upsert_credential(db, "OPENROUTER_API_KEY", secret)
    assert secret not in cred.encrypted_value
    assert secret not in cred.masked_preview
    assert cred.masked_preview.endswith("9876")
    assert await settings_service.get_credential_plaintext(db, "OPENROUTER_API_KEY") == secret


@pytest.mark.asyncio
async def test_ai_defaults_use_openrouter(db):
    await settings_service.seed_default_settings(db)
    assert await settings_service.get_setting_value(db, "ai.provider") == "openrouter"
    assert await settings_service.get_setting_value(db, "ai.model_id") == "openai/o3"


@pytest.mark.asyncio
async def test_migrates_old_openai_stock_defaults(db):
    await settings_service.seed_default_settings(db)
    await settings_service.update_setting(db, "ai.provider", "openai")
    await settings_service.update_setting(db, "ai.model_id", "o3")
    await settings_service.seed_default_settings(db)
    assert await settings_service.get_setting_value(db, "ai.provider") == "openrouter"
    assert await settings_service.get_setting_value(db, "ai.model_id") == "openai/o3"


@pytest.mark.asyncio
async def test_unknown_credential_name_rejected(db):
    with pytest.raises(KeyError):
        await settings_service.upsert_credential(db, "SOME_RANDOM_KEY", "x")
