"""
st.session_state helpers. Centralizes the session-state keys this app
uses so they're defined once, not scattered as string literals across
every page/component.
"""
import streamlit as st

from database.models import User

_AUTH_KEY = "authenticated_user"
_ROLE_KEY = "user_role"
_SELECTED_PATIENT_ID_KEY = "selected_patient_id"


def login(user: User) -> None:
    st.session_state[_AUTH_KEY] = {
        "id": user.id,
        "name": user.name,
        "email": user.email,
        "patient_id": user.patient_id,
    }
    st.session_state[_ROLE_KEY] = user.role.value


def logout() -> None:
    for key in (_AUTH_KEY, _ROLE_KEY, _SELECTED_PATIENT_ID_KEY):
        st.session_state.pop(key, None)


def is_authenticated() -> bool:
    return _AUTH_KEY in st.session_state


def current_user() -> dict | None:
    return st.session_state.get(_AUTH_KEY)


def current_role() -> str | None:
    return st.session_state.get(_ROLE_KEY)


def get_selected_patient_id() -> int | None:
    return st.session_state.get(_SELECTED_PATIENT_ID_KEY)


def set_selected_patient_id(patient_id: int) -> None:
    st.session_state[_SELECTED_PATIENT_ID_KEY] = patient_id


def require_login() -> None:
    """Call at the top of every page (including files under pages/, which
    Streamlit's multipage nav lets a user navigate to directly - session
    state is shared across pages in the same browser session, so this
    check works consistently everywhere it's called)."""
    if not is_authenticated():
        st.warning("Please log in to continue.")
        st.stop()


def require_role(*allowed_roles: str) -> None:
    require_login()
    if current_role() not in allowed_roles:
        st.error("You do not have permission to view this page.")
        st.stop()
