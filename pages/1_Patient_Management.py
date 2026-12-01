import streamlit as st

from auth import session
from components.navigation import render_header
from components.notifications import show_error, show_success, show_validation_errors
from database.connection import get_session
from database.repository import get_patient, list_patients
from services.patient_service import (
    PermissionError_, archive_patient, create_patient, patient_display_age,
    reactivate_patient, update_patient,
)
from utils.constants import GENDERS

st.set_page_config(page_title="Patient Management", page_icon="🗂️", layout="wide")

session.require_role("ADMIN")  # DOCTOR/PATIENT cannot reach this page's content
render_header()

st.markdown("## Patient Management")
db = get_session()

try:
    tab_create, tab_edit, tab_archived = st.tabs(["Create Patient", "Edit / Archive", "Archived Patients"])

    with tab_create:
        st.markdown("#### Create a new patient")
        with st.form("create_patient_form"):
            c1, c2 = st.columns(2)
            first_name = c1.text_input("First name *")
            last_name = c2.text_input("Last name *")
            dob = c1.date_input("Date of birth *", value=None, min_value=None, max_value=None)
            gender = c2.selectbox("Gender *", GENDERS)
            phone = c1.text_input("Phone number")
            email = c2.text_input("Email")
            emergency = c1.text_input("Emergency contact phone")
            insurance = c2.text_input("Insurance provider")
            patient_identifier = st.text_input("Patient ID (leave blank to auto-generate)")
            submitted = st.form_submit_button("Create patient", use_container_width=True)

        if submitted:
            try:
                patient, errors = create_patient(
                    db, role=session.current_role(),
                    first_name=first_name, last_name=last_name, date_of_birth=dob,
                    gender=gender, phone_number=phone, email=email,
                    emergency_contact_phone=emergency, insurance_provider=insurance,
                    patient_identifier=patient_identifier,
                )
            except PermissionError_ as exc:
                show_error(str(exc))
            except Exception as exc:
                show_error("Unable to create this patient. Please check the form and try again.", exc)
            else:
                if errors:
                    show_validation_errors(errors)
                else:
                    show_success(f"Created patient {patient.first_name} {patient.last_name} ({patient.patient_identifier}).")

    with tab_edit:
        st.markdown("#### Edit or archive an existing patient")
        active_patients = list_patients(db, include_archived=False)

        if not active_patients:
            st.info("No active patients to edit.")
        else:
            options = {f"{p.first_name} {p.last_name} ({p.patient_identifier})": p.id for p in active_patients}
            chosen_label = st.selectbox("Select a patient", list(options.keys()), key="edit_patient_select")
            patient = get_patient(db, options[chosen_label])

            with st.form("edit_patient_form"):
                c1, c2 = st.columns(2)
                first_name = c1.text_input("First name *", value=patient.first_name)
                last_name = c2.text_input("Last name *", value=patient.last_name)
                dob = c1.date_input("Date of birth *", value=patient.date_of_birth)
                gender = c2.selectbox("Gender *", GENDERS, index=GENDERS.index(patient.gender) if patient.gender in GENDERS else 0)
                phone = c1.text_input("Phone number", value=patient.phone_number or "")
                email = c2.text_input("Email", value=patient.email or "")
                emergency = c1.text_input("Emergency contact phone", value=patient.emergency_contact_phone or "")
                insurance = c2.text_input("Insurance provider", value=patient.insurance_provider or "")
                save = st.form_submit_button("Save changes", use_container_width=True)

            if save:
                try:
                    updated, errors = update_patient(
                        db, role=session.current_role(), patient=patient,
                        first_name=first_name, last_name=last_name, date_of_birth=dob,
                        gender=gender, phone_number=phone, email=email,
                        emergency_contact_phone=emergency, insurance_provider=insurance,
                    )
                except PermissionError_ as exc:
                    show_error(str(exc))
                except Exception as exc:
                    show_error("Unable to save changes. Please try again.", exc)
                else:
                    if errors:
                        show_validation_errors(errors)
                    else:
                        show_success("Patient updated.")

            st.divider()
            st.markdown("##### Archive this patient")
            st.caption("Archiving hides the patient from the default list (soft-delete) - it does not permanently delete their record.")
            if st.button("Archive patient", key="archive_button"):
                try:
                    archive_patient(db, role=session.current_role(), patient=patient)
                except PermissionError_ as exc:
                    show_error(str(exc))
                except Exception as exc:
                    show_error("Unable to archive this patient.", exc)
                else:
                    show_success(f"{patient.first_name} {patient.last_name} archived.")
                    st.rerun()

    with tab_archived:
        st.markdown("#### Archived patients")
        all_patients = list_patients(db, include_archived=True)
        archived = [p for p in all_patients if not p.is_active]

        if not archived:
            st.info("No archived patients.")
        else:
            for p in archived:
                c1, c2, c3 = st.columns([3, 1, 1])
                c1.write(f"{p.first_name} {p.last_name} ({p.patient_identifier})")
                c2.write(f"Age {patient_display_age(p)}")
                if c3.button("Reactivate", key=f"reactivate_{p.id}"):
                    try:
                        reactivate_patient(db, role=session.current_role(), patient=p)
                    except PermissionError_ as exc:
                        show_error(str(exc))
                    else:
                        show_success(f"{p.first_name} {p.last_name} reactivated.")
                        st.rerun()
finally:
    db.close()
