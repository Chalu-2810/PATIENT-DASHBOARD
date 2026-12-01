import streamlit as st

from auth import session
from components.search import render_search_box
from services.patient_service import list_visible_patients, patient_display_age


def render_sidebar(db) -> None:
    with st.sidebar:
        st.markdown("#### Patients")

        role = session.current_role()
        user = session.current_user()

        query = render_search_box()

        patients = list_visible_patients(
            db, role=role, user_patient_id=user.get("patient_id"), search=query
        )

        if not patients:
            if query:
                st.info(f'No patients found for "{query}".')
            else:
                st.info("No patients to display.")
            return

        selected_id = session.get_selected_patient_id()
        if selected_id is None or not any(p.id == selected_id for p in patients):
            session.set_selected_patient_id(patients[0].id)
            selected_id = patients[0].id

        for patient in patients:
            is_selected = patient.id == selected_id
            label = f"{'➡️ ' if is_selected else ''}{patient.first_name} {patient.last_name}"
            sub = f"{patient.gender}, {patient_display_age(patient)}"

            if st.button(
                f"{label}\n{sub}",
                key=f"select_patient_{patient.id}",
                use_container_width=True,
                type="primary" if is_selected else "secondary",
            ):
                session.set_selected_patient_id(patient.id)
                st.rerun()
