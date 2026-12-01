import plotly.express as px
import streamlit as st

from auth import session
from components.navigation import render_header
from components.notifications import show_error
from database.connection import get_session
from services.analytics_service import get_summary_stats

st.set_page_config(page_title="Analytics", page_icon="📊", layout="wide")

session.require_role("ADMIN")  # Per the role spec, only ADMIN can view analytics
render_header()

st.markdown("## Analytics")
st.caption("Computed from the actual database - not hardcoded figures.")

db = get_session()
try:
    try:
        stats = get_summary_stats(db)
    except Exception as exc:
        show_error("Unable to load analytics right now.", exc)
        st.stop()

    c1, c2, c3 = st.columns(3)
    c1.metric("Active Patients", stats["active_patients"])
    c2.metric("Average Age", stats["average_age"])
    c3.metric("Elevated Blood Pressure", stats["elevated_bp_count"])

    st.divider()

    col_left, col_right = st.columns(2)

    with col_left:
        st.markdown("#### Gender Distribution")
        dist = stats["gender_distribution"]
        if dist:
            fig = px.pie(names=list(dist.keys()), values=list(dist.values()), hole=0.4)
            fig.update_layout(margin=dict(l=10, r=10, t=10, b=10), height=300)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No patient data yet.")

    with col_right:
        st.markdown("#### Age Distribution")
        ages = stats["age_list"]
        if ages:
            fig = px.histogram(x=ages, nbins=10, labels={"x": "Age"})
            fig.update_layout(margin=dict(l=10, r=10, t=10, b=10), height=300)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No patient data yet.")

    st.divider()
    st.markdown("#### Most Common Diagnoses")
    common = stats["common_diagnoses"]
    if common:
        fig = px.bar(
            x=[c[1] for c in common], y=[c[0] for c in common], orientation="h",
            labels={"x": "Patients", "y": ""},
        )
        fig.update_layout(margin=dict(l=10, r=10, t=10, b=10), height=300)
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No diagnosis records yet.")

finally:
    db.close()
