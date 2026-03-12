"""
Security utilities: field encryption and decryption using Fernet symmetric encryption.
"""

import os
import base64
from cryptography.fernet import Fernet


def _get_fernet() -> Fernet:
    """Build a Fernet instance from ENCRYPTION_KEY env var."""
    raw_key = os.getenv("ENCRYPTION_KEY", "")
    if not raw_key:
        # Generate a default key for dev mode (not suitable for production)
        raw_key = "legalease_dev_default_key_32chars"
    # Fernet requires 32 URL-safe base64-encoded bytes
    padded = raw_key.encode("utf-8")[:32].ljust(32, b"0")
    key = base64.urlsafe_b64encode(padded)
    return Fernet(key)


def encrypt_field(value: str) -> str:
    """Encrypt a string field. Returns base64-encoded ciphertext."""
    if not value:
        return value
    f = _get_fernet()
    return f.encrypt(value.encode("utf-8")).decode("utf-8")


def decrypt_field(token: str) -> str:
    """Decrypt an encrypted field. Returns plaintext."""
    if not token:
        return token
    f = _get_fernet()
    return f.decrypt(token.encode("utf-8")).decode("utf-8")


def sanitize_input(text: str) -> str:
    """Basic sanitization: strip leading/trailing whitespace and remove null bytes."""
    if not text:
        return ""
    return text.strip().replace("\x00", "")
