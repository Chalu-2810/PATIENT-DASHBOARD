import plotly.graph_objects as go
import streamlit as st


def render_blood_pressure_chart(vitals: list[dict]) -> None:
    if not vitals:
        st.info("No blood pressure measurements recorded yet.")
        return

    recent = vitals[-6:]  # last 6 readings, matching the original design's "Last 6 months" framing
    dates = [v["recorded_at"].strftime("%b %d") for v in recent]
    systolic = [v["systolic_bp"] for v in recent]
    diastolic = [v["diastolic_bp"] for v in recent]

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=dates, y=systolic, mode="lines+markers", name="Systolic",
        line=dict(color="#E66FD2", width=3), marker=dict(size=8),
    ))
    fig.add_trace(go.Scatter(
        x=dates, y=diastolic, mode="lines+markers", name="Diastolic",
        line=dict(color="#8C6FE6", width=3), marker=dict(size=8),
    ))

    if len(recent) == 1:
        # A single point still renders fine as markers, but a line chart
        # with one point can look like an error - note it explicitly.
        st.caption("Only one measurement on record - trend will appear as more readings are added.")

    fig.update_layout(
        yaxis_title="mmHg",
        yaxis=dict(range=[40, 200]),
        margin=dict(l=20, r=20, t=20, b=20),
        height=320,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        plot_bgcolor="rgba(0,0,0,0)",
    )

    st.plotly_chart(fig, use_container_width=True)

    latest = recent[-1]
    c1, c2 = st.columns(2)
    c1.metric("Systolic", latest["systolic_bp"], help=latest["systolic_level"])
    c2.metric("Diastolic", latest["diastolic_bp"], help=latest["diastolic_level"])
