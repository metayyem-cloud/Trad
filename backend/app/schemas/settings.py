from datetime import datetime
from typing import Any

from pydantic import BaseModel


class SettingOut(BaseModel):
    key: str
    category: str
    value: Any
    description: str


class SettingUpdate(BaseModel):
    value: Any


class CredentialIn(BaseModel):
    name: str  # OPENROUTER_API_KEY | OPENAI_API_KEY | DATABENTO_API_KEY | TELEGRAM_BOT_TOKEN | TELEGRAM_CHAT_ID | NEWS_API_KEY
    value: str


class CredentialOut(BaseModel):
    name: str
    provider: str
    masked_preview: str
    status: str
    last_success_at: datetime | None
    last_error: str


class ConnectionTestResult(BaseModel):
    provider: str
    ok: bool
    message: str
