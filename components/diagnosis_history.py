import streamlit as st

from utils.formatting import format_date


def render_diagnosis_history(diagnoses: list[dict]) -> None:
    if not diagnoses:
        st.info("No diagnosis records for this patient.")
        return

    for d in diagnoses:
        with st.expander(f"**{d['name']}** — {d['status']}", expanded=False):
            st.write(d["description"] or "No description recorded.")
            c1, c2 = st.columns(2)
            c1.caption(f"Recorded: {format_date(d['date'])}")
            if d["provider"]:
                c2.caption(f"Physician: {d['provider']}")
