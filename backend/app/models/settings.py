from datetime import datetime

from sqlalchemy import JSON, DateTime, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, TimestampMixin


class AppSetting(Base, TimestampMixin):
    """Dashboard-editable configuration. Values are stored as JSON so booleans,
    numbers, strings and lists round-trip with correct types."""

    __tablename__ = "app_settings"

    key: Mapped[str] = mapped_column(String(128), primary_key=True)
    category: Mapped[str] = mapped_column(String(64), index=True)
    value: Mapped[dict] = mapped_column(JSON)  # stored as {"v": <value>}
    description: Mapped[str] = mapped_column(Text, default="")


class ApiCredential(Base, TimestampMixin):
    """API secrets, encrypted at rest with Fernet. `encrypted_value` is never
    exposed by the API — only `masked_preview`."""

    __tablename__ = "api_credentials"

    name: Mapped[str] = mapped_column(String(64), primary_key=True)  # e.g. OPENAI_API_KEY
    provider: Mapped[str] = mapped_column(String(64), index=True)  # openai | databento | telegram | news
    encrypted_value: Mapped[str] = mapped_column(Text)
    masked_preview: Mapped[str] = mapped_column(String(32), default="")
    status: Mapped[str] = mapped_column(String(16), default="UNTESTED")  # CONNECTED | DISCONNECTED | UNTESTED
    last_success_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    last_error: Mapped[str] = mapped_column(Text, default="")
