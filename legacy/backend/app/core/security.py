"""
Password hashing and JWT helpers.

Uses the `bcrypt` library directly rather than passlib's bcrypt wrapper.
passlib (last released 2020) is incompatible with bcrypt>=4.1's API
(confirmed while building this: passlib raises
`AttributeError: module 'bcrypt' has no attribute '__about__'` and then a
ValueError on hashing). Calling bcrypt directly avoids depending on an
unmaintained compatibility shim.
"""
from datetime import datetime, timedelta, timezone

import bcrypt
from jose import JWTError, jwt

from app.core.config import get_settings

settings = get_settings()

# bcrypt has a hard 72-byte input limit; passwords are truncated at the
# byte level (not char level, to stay correct for multi-byte UTF-8) before
# hashing, same behavior bcrypt itself enforces.
_BCRYPT_MAX_BYTES = 72


def _prepare_password(password: str) -> bytes:
    return password.encode("utf-8")[:_BCRYPT_MAX_BYTES]


def hash_password(password: str) -> str:
    hashed = bcrypt.hashpw(_prepare_password(password), bcrypt.gensalt())
    return hashed.decode("utf-8")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    try:
        return bcrypt.checkpw(_prepare_password(plain_password), hashed_password.encode("utf-8"))
    except ValueError:
        # Malformed hash in the DB - treat as a failed verification, not a 500.
        return False


def create_access_token(subject: str, role: str, expires_minutes: int | None = None) -> str:
    expire = datetime.now(timezone.utc) + timedelta(
        minutes=expires_minutes if expires_minutes is not None else settings.ACCESS_TOKEN_EXPIRE_MINUTES
    )
    payload = {"sub": subject, "role": role, "exp": expire}
    return jwt.encode(payload, settings.JWT_SECRET, algorithm=settings.JWT_ALGORITHM)


def decode_access_token(token: str) -> dict:
    """Raises jose.JWTError if the token is invalid, expired, or malformed."""
    return jwt.decode(token, settings.JWT_SECRET, algorithms=[settings.JWT_ALGORITHM])
