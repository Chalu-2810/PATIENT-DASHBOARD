"""
Login logic. Deliberately NOT JWT-based (see audit note in the final
report): this is a monolithic, server-rendered Streamlit app, not a
separate API with external clients, so st.session_state is the correct
native session mechanism - carrying JWT over from the old FastAPI project
would add a signing-key/expiry surface with no actual client to justify it.
"""
from dataclasses import dataclass

from sqlalchemy.orm import Session

from auth.password import verify_password
from database.models import User
from database.repository import get_user_by_email


@dataclass
class AuthResult:
    success: bool
    user: User | None = None
    error: str | None = None


def authenticate(db: Session, email: str, password: str) -> AuthResult:
    if not email or not password:
        return AuthResult(success=False, error="Email and password are required.")

    user = get_user_by_email(db, email)

    # Same error for "no such user" and "wrong password" - distinguishing
    # them would let an attacker enumerate valid emails. Same principle
    # already applied in the original FastAPI login endpoint.
    generic_error = "Incorrect email or password."

    if user is None or not verify_password(password, user.password_hash):
        return AuthResult(success=False, error=generic_error)

    if not user.is_active:
        return AuthResult(success=False, error="This account has been deactivated.")

    return AuthResult(success=True, user=user)
