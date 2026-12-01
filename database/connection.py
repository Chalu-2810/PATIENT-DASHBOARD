"""
Database engine/session management.

Default: SQLite at data/patient_dashboard.db, auto-created on first run -
required so this works on Streamlit Community Cloud with zero manual setup
(no "alembic upgrade head" step, per spec).

Optional: set DATABASE_URL (via st.secrets or an environment variable) to
point at a real PostgreSQL instance instead. SQLite is never mandatory;
Postgres is never mandatory either - whichever is configured wins.
"""
import os
from pathlib import Path

import streamlit as st
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from database.models import Base

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
DEFAULT_SQLITE_PATH = DATA_DIR / "patient_dashboard.db"


def _secrets_file_exists() -> bool:
    candidates = [
        Path(__file__).resolve().parent.parent / ".streamlit" / "secrets.toml",
        Path.home() / ".streamlit" / "secrets.toml",
    ]
    return any(p.exists() for p in candidates)


def _get_database_url() -> str:
    # st.secrets itself displays a visible "No secrets found" error (a
    # Streamlit framework side-effect, not just a raised exception) the
    # moment it's accessed with no secrets.toml present - confirmed via
    # AppTest, which showed that error rendering to the user even though
    # a try/except around st.secrets.get() correctly caught the
    # exception. Checking the file exists first means st.secrets is
    # never touched at all on a fresh local clone or a Streamlit Cloud
    # deployment with no DATABASE_URL secret configured.
    secret_url = None
    if _secrets_file_exists():
        try:
            secret_url = st.secrets.get("DATABASE_URL")
        except Exception:
            secret_url = None

    url = secret_url or os.environ.get("DATABASE_URL")
    if url:
        return url

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    return f"sqlite:///{DEFAULT_SQLITE_PATH}"


@st.cache_resource
def get_engine():
    """Cached per Streamlit server process - created once, reused across
    reruns and sessions, per the spec's guidance on st.cache_resource for
    DB engine/connection resources."""
    url = _get_database_url()
    connect_args = {"check_same_thread": False} if url.startswith("sqlite") else {}
    engine = create_engine(url, connect_args=connect_args, pool_pre_ping=not url.startswith("sqlite"))
    Base.metadata.create_all(bind=engine)
    return engine


def get_session() -> Session:
    """One session per call. Streamlit's execution model reruns the whole
    script on every interaction, so a short-lived session per call (rather
    than one long-lived global session) avoids stale/stuck transactions
    across reruns."""
    engine = get_engine()
    SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    return SessionLocal()


def is_using_sqlite() -> bool:
    return str(get_engine().url).startswith("sqlite")
