"""
Encryption for stored passwords.

The vault key is derived from the user's master password (PBKDF2-HMAC-SHA256)
with a per-user random salt. The key is never written to disk and only lives
in memory while the user is logged in. A stolen database file is useless
without the master password.
"""
import base64
import hashlib
import os

from cryptography.fernet import Fernet

ITERATIONS = 600_000  # OWASP-recommended minimum for PBKDF2-HMAC-SHA256


def generate_salt() -> str:
    return base64.urlsafe_b64encode(os.urandom(16)).decode()


def _derive_key(master_password: str, salt: str) -> bytes:
    raw = hashlib.pbkdf2_hmac(
        "sha256",
        master_password.encode(),
        base64.urlsafe_b64decode(salt.encode()),
        ITERATIONS,
        dklen=32,
    )
    return base64.urlsafe_b64encode(raw)


class Vault:
    """Holds the encryption key for one logged-in session."""

    def __init__(self, master_password: str, salt: str):
        self._fernet = Fernet(_derive_key(master_password, salt))

    def encrypt(self, text: str) -> str:
        return self._fernet.encrypt(text.encode()).decode()

    def decrypt(self, token: str) -> str:
        """Raises cryptography.fernet.InvalidToken if the key is wrong or data is tampered."""
        return self._fernet.decrypt(token.encode()).decode()
