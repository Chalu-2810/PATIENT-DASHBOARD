import streamlit as st

from components.diagnostic_table import render_diagnostic_table


def render_lab_results(lab_results: list[dict]) -> None:
    if not lab_results:
        st.info("No lab results recorded for this patient.")
        return

    statuses = sorted({r["status"] for r in lab_results})
    selected_statuses = st.multiselect(
        "Filter by status", options=statuses, default=statuses, key="lab_status_filter"
    )

    filtered = [r for r in lab_results if r["status"] in selected_statuses]
    if not filtered:
        st.info("No lab results match the selected filter.")
        return

    render_diagnostic_table(filtered)
