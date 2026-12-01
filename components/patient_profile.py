import streamlit as st

from services.patient_service import patient_display_age
from utils.formatting import format_date


def render_patient_profile(patient) -> None:
    col1, col2 = st.columns([1, 2])

    with col1:
        if patient.profile_picture_url:
            st.image(patient.profile_picture_url, width=120)
        else:
            st.markdown("🧑 *(no photo)*")

    with col2:
        st.markdown(f"#### {patient.first_name} {patient.last_name}")
        st.caption(f"Patient ID: {patient.patient_identifier}")

        info_rows = [
            ("📅 Date of Birth", format_date(patient.date_of_birth)),
            ("🎂 Age", f"{patient_display_age(patient)}"),
            ("⚧ Gender", patient.gender),
            ("📞 Contact", patient.phone_number or "—"),
            ("🚨 Emergency Contact", patient.emergency_contact_phone or "—"),
            ("🛡️ Insurance", patient.insurance_provider or "—"),
        ]
        for label, value in info_rows:
            c1, c2 = st.columns([1, 1])
            c1.markdown(f"**{label}**")
            c2.write(value)

        if not patient.is_active:
            st.warning("This patient record is archived.")
