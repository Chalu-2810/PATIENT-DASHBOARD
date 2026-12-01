"""
Password hashing via the `bcrypt` library directly, not `passlib`.

Reused from the original FastAPI project (legacy/backend/app/core/security.py),
where this was verified necessary: passlib (unmaintained since 2020) is
incompatible with bcrypt>=4.1's API and raises on hashing. Calling bcrypt
directly avoids that unmaintained compatibility shim entirely.
"""
import bcrypt

_BCRYPT_MAX_BYTES = 72  # bcrypt's own input limit


def _prepare(password: str) -> bytes:
    return password.encode("utf-8")[:_BCRYPT_MAX_BYTES]


def hash_password(password: str) -> str:
    return bcrypt.hashpw(_prepare(password), bcrypt.gensalt()).decode("utf-8")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    try:
        return bcrypt.checkpw(_prepare(plain_password), hashed_password.encode("utf-8"))
    except ValueError:
        return False
