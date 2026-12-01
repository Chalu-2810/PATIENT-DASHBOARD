import streamlit as st

from utils.formatting import format_date


def _level_badge(level: str | None) -> str:
    if level is None:
        return ""
    icon = {"Higher than Average": "🔺", "Lower than Average": "🔻", "Normal": "✅"}.get(level, "")
    return f"{icon} {level}"


def render_vital_cards(latest_vital: dict | None) -> None:
    if latest_vital is None:
        st.info("No vital signs have been recorded for this patient yet.")
        return

    cols = st.columns(5)
    cards = [
        ("🫁 Respiratory Rate", latest_vital["respiratory_rate"], "bpm", latest_vital["respiratory_rate_level"]),
        ("🌡️ Temperature", latest_vital["temperature"], "°F", latest_vital["temperature_level"]),
        ("❤️ Heart Rate", latest_vital["heart_rate"], "bpm", latest_vital["heart_rate_level"]),
        ("🩸 Oxygen Saturation", latest_vital["oxygen_saturation"], "%", latest_vital["oxygen_saturation_level"]),
        ("🩺 Blood Pressure", f"{latest_vital['systolic_bp']}/{latest_vital['diastolic_bp']}", "mmHg",
         latest_vital["systolic_level"]),
    ]
    for col, (label, value, unit, level) in zip(cols, cards):
        with col:
            st.metric(label, f"{value} {unit}" if value is not None else "—")
            if level:
                st.caption(_level_badge(level))

    st.caption(f"Last recorded: {format_date(latest_vital['recorded_at'].date())}")
