"""Encrypted secret storage helpers.

API keys are encrypted at rest with Fernet (AES-128-CBC + HMAC). The key comes
from the APP_SECRET_KEY environment variable and is never stored in the
database. Secrets are never returned to the frontend — only masked previews.
"""
from cryptography.fernet import Fernet, InvalidToken

from app.core.config import get_settings


class SecretCipher:
    def __init__(self, key: str | None = None) -> None:
        key = key or get_settings().app_secret_key
        if not key:
            raise RuntimeError(
                "APP_SECRET_KEY is not set. Generate one with: "
                "python -c \"from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())\""
            )
        self._fernet = Fernet(key.encode())

    def encrypt(self, plaintext: str) -> str:
        return self._fernet.encrypt(plaintext.encode()).decode()

    def decrypt(self, ciphertext: str) -> str:
        try:
            return self._fernet.decrypt(ciphertext.encode()).decode()
        except InvalidToken as exc:
            raise ValueError("Failed to decrypt secret — APP_SECRET_KEY may have changed.") from exc


def mask_secret(plaintext: str) -> str:
    """Return a safe preview like 'sk-…f3a9'. Never reveals the full value."""
    if not plaintext:
        return ""
    if len(plaintext) <= 8:
        return "…" + plaintext[-2:]
    return plaintext[:3] + "…" + plaintext[-4:]
