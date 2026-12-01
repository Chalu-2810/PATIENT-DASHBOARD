import pandas as pd
import streamlit as st

from utils.constants import STATUS_COLORS


def _status_style(status: str) -> str:
    color = STATUS_COLORS.get(status, "#878787")
    return f"background-color: {color}22; color: {color}; font-weight: 600;"


def render_diagnostic_table(lab_results: list[dict]) -> None:
    if not lab_results:
        st.info("No lab/diagnostic results recorded for this patient.")
        return

    df = pd.DataFrame([
        {
            "Test": r["test_name"],
            "Result": f"{r['result']} {r['unit']}".strip(),
            "Reference Range": r["reference_range"],
            "Status": r["status"],
            "Date": r["date"].strftime("%b %d, %Y"),
        }
        for r in lab_results
    ])

    styled = df.style.map(lambda v: _status_style(v) if v in STATUS_COLORS else "", subset=["Status"])
    st.dataframe(styled, use_container_width=True, hide_index=True)
