"""Encrypt the shared API key before it reaches the database.

The Fernet key comes from ``AI_CREDENTIALS_KEY`` when set; otherwise it is
derived from ``DJANGO_SECRET_KEY``. Rotating SECRET_KEY without setting the
dedicated env var makes previously stored keys undecryptable — the UI then
asks the admin to enter the key again.
"""
import base64
import hashlib

from cryptography.fernet import Fernet, InvalidToken
from django.conf import settings


def _fernet() -> Fernet:
    raw = getattr(settings, "AI_CREDENTIALS_KEY", "") or ""
    if raw:
        key = raw.encode()
    else:
        digest = hashlib.sha256(f"{settings.SECRET_KEY}:ai-credentials".encode()).digest()
        key = base64.urlsafe_b64encode(digest)
    return Fernet(key)


def encrypt(value: str) -> str:
    return _fernet().encrypt(value.encode()).decode()


def decrypt(value: str) -> str:
    return _fernet().decrypt(value.encode()).decode()


def key_last4(value: str) -> str:
    value = (value or "").strip()
    return value[-4:] if value else ""


def mask(last4: str) -> str:
    return f"••••{last4}" if last4 else ""


class CredentialError(Exception):
    pass
