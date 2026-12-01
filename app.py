"""
Patient Dashboard - Streamlit entry point.

Run with: streamlit run app.py

This file orchestrates the application; it does not contain business
logic itself (that lives in services/), query logic (database/), or
rendering detail beyond page layout (components/).
"""
import streamlit as st

from auth import session
from auth.authentication import authenticate
from components.blood_pressure_chart import render_blood_pressure_chart
from components.diagnosis_history import render_diagnosis_history
from components.lab_results import render_lab_results
from components.navigation import render_header
from components.notifications import show_error
from components.patient_profile import render_patient_profile
from components.sidebar import render_sidebar
from components.vital_cards import render_vital_cards
from database.connection import get_session, is_using_sqlite
from database.seed import database_has_data, seed_database
from services.diagnosis_service import get_diagnosis_history
from services.laboratory_service import get_lab_results
from services.patient_service import get_visible_patient
from services.vitals_service import get_latest_vital, get_vitals_with_levels

st.set_page_config(page_title="Patient Dashboard", page_icon="🏥", layout="wide")


def initialize_database() -> None:
    """Runs once per server process (not once per rerun) - checks if the
    DB already has data and only seeds if it's genuinely empty, so this
    is safe to call on every app.py execution."""
    db = get_session()
    try:
        if not database_has_data(db):
            with st.spinner("Setting up demo database for the first time…"):
                seed_database(db)
    except Exception as exc:
        show_error(
            "Unable to initialize the database. Please check your database configuration "
            "and try again.",
            exc,
        )
        st.stop()
    finally:
        db.close()


def render_login() -> None:
    st.markdown("## 🏥 Tech.Care — Patient Dashboard")
    st.caption(
        "Synthetic demonstration data only. Not for real clinical use. "
        "See the README for the full data/security disclaimer."
    )

    with st.form("login_form"):
        email = st.text_input("Email")
        password = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Sign in", use_container_width=True)

    if submitted:
        db = get_session()
        try:
            result = authenticate(db, email, password)
        except Exception as exc:
            show_error("Something went wrong while signing in. Please try again.", exc)
            return
        finally:
            db.close()

        if result.success:
            session.login(result.user)
            st.rerun()
        else:
            st.error(result.error)

    with st.expander("Demo credentials"):
        st.code(
            "Doctor:  demo@patientdashboard.app  /  DemoPassword123!\n"
            "Admin:   admin@patientdashboard.app / DemoPassword123!\n"
            "Patient: patient@patientdashboard.app / DemoPassword123!",
            language="text",
        )


def render_dashboard() -> None:
    render_header()
    db = get_session()
    try:
        render_sidebar(db)

        patient_id = session.get_selected_patient_id()
        user = session.current_user()
        role = session.current_role()

        if patient_id is None:
            st.info("No patient selected.")
            return

        patient = get_visible_patient(db, role=role, user_patient_id=user.get("patient_id"), patient_id=patient_id)
        if patient is None:
            st.error("Patient not found, or you do not have permission to view this record.")
            return

        render_patient_profile(patient)
        st.divider()

        tab_vitals, tab_bp, tab_diagnosis, tab_labs = st.tabs(
            ["Vitals", "Blood Pressure", "Diagnosis History", "Lab Results"]
        )

        with tab_vitals:
            try:
                latest = get_latest_vital(db, patient.id)
                render_vital_cards(latest)
            except Exception as exc:
                show_error("Unable to load vitals for this patient.", exc)

        with tab_bp:
            try:
                vitals = get_vitals_with_levels(db, patient.id)
                render_blood_pressure_chart(vitals)
            except Exception as exc:
                show_error("Unable to load the blood pressure chart.", exc)

        with tab_diagnosis:
            try:
                diagnoses = get_diagnosis_history(db, patient.id)
                render_diagnosis_history(diagnoses)
            except Exception as exc:
                show_error("Unable to load diagnosis history.", exc)

        with tab_labs:
            try:
                labs = get_lab_results(db, patient.id)
                render_lab_results(labs)
            except Exception as exc:
                show_error("Unable to load lab results.", exc)

    finally:
        db.close()


def main() -> None:
    initialize_database()

    if not session.is_authenticated():
        render_login()
        return

    render_dashboard()

    if is_using_sqlite():
        st.sidebar.caption("Database: SQLite (demo mode)")
    else:
        st.sidebar.caption("Database: PostgreSQL")


if __name__ == "__main__":
    main()
