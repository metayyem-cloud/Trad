import pytest

from app.core.secrets import SecretCipher, mask_secret

TEST_KEY = "MDEyMzQ1Njc4OWFiY2RlZjAxMjM0NTY3ODlhYmNkZWY="


def test_encrypt_decrypt_roundtrip():
    cipher = SecretCipher(TEST_KEY)
    secret = "sk-proj-abc123XYZ"
    encrypted = cipher.encrypt(secret)
    assert encrypted != secret
    assert cipher.decrypt(encrypted) == secret


def test_decrypt_with_wrong_key_fails():
    from cryptography.fernet import Fernet

    encrypted = SecretCipher(TEST_KEY).encrypt("secret-value")
    other = SecretCipher(Fernet.generate_key().decode())
    with pytest.raises(ValueError):
        other.decrypt(encrypted)


def test_missing_key_raises(monkeypatch):
    import app.core.secrets as secrets_module

    class FakeSettings:
        app_secret_key = ""

    monkeypatch.setattr(secrets_module, "get_settings", lambda: FakeSettings())
    with pytest.raises(RuntimeError):
        SecretCipher()


def test_mask_secret_never_reveals_full_value():
    secret = "sk-proj-abcdefghijklmnop1234"
    masked = mask_secret(secret)
    assert secret not in masked
    assert masked == "sk-…1234"
    assert mask_secret("short") == "…rt"
    assert mask_secret("") == ""
