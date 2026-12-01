import streamlit as st


def render_search_box(key: str = "patient_search") -> str:
    """Real search input - filtering happens via repository.list_patients'
    search parameter (name/last name/patient ID/email), not a client-side
    hardcoded list."""
    return st.text_input(
        "Search patients",
        key=key,
        placeholder="Name, patient ID, or email…",
        label_visibility="collapsed",
    )
