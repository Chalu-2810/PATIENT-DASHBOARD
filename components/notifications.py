"""
Consistent, user-friendly messaging. Never surfaces a raw exception or
traceback to the user - real error detail goes to logging instead.
"""
import logging

import streamlit as st

logger = logging.getLogger("patient_dashboard")


def show_error(user_message: str, exc: Exception | None = None) -> None:
    if exc is not None:
        logger.error("%s | technical detail: %s", user_message, exc, exc_info=True)
    st.error(user_message)


def show_success(message: str) -> None:
    st.success(message)


def show_validation_errors(errors: list[str]) -> None:
    for e in errors:
        st.warning(e)
