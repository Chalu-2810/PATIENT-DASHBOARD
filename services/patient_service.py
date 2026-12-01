"""
Patient business logic. This is where role-based access is actually
enforced for data visibility - not just hidden in the UI. A PATIENT-role
user calling list_visible_patients() or get_visible_patient() literally
cannot receive another patient's record back from this layer, regardless
of what any component does or doesn't render.
"""
from datetime import date
from typing import Optional

from sqlalchemy.orm import Session

from database import repository
from database.models import Patient
from database.repository import patient_identifier_exists
from utils.formatting import calculate_age
from utils.validation import validate_patient_form


class PermissionError_(Exception):
    """Raised when a role attempts an action it isn't allowed to perform.
    (Named with a trailing underscore to avoid shadowing the builtin.)"""


def list_visible_patients(db: Session, role: str, user_patient_id: Optional[int], search: str = "",
                           include_archived: bool = False) -> list[Patient]:
    if role == "PATIENT":
        if user_patient_id is None:
            return []
        patient = repository.get_patient(db, user_patient_id)
        return [patient] if patient else []

    return repository.list_patients(db, include_archived=include_archived, search=search)


def get_visible_patient(db: Session, role: str, user_patient_id: Optional[int], patient_id: int) -> Optional[Patient]:
    if role == "PATIENT" and patient_id != user_patient_id:
        return None  # Not "403 shown in UI" - simply cannot retrieve it, by design.
    return repository.get_patient(db, patient_id)


def create_patient(db: Session, role: str, *, first_name: str, last_name: str, date_of_birth: date,
                    gender: str, phone_number: str = "", email: str = "",
                    emergency_contact_phone: str = "", insurance_provider: str = "",
                    patient_identifier: str = "") -> tuple[Optional[Patient], list[str]]:
    if role not in ("ADMIN",):
        raise PermissionError_("Only ADMIN users can create patients.")

    errors = validate_patient_form(first_name, last_name, date_of_birth, gender, email)

    if patient_identifier and patient_identifier_exists(db, patient_identifier):
        errors.append(f"Patient ID '{patient_identifier}' is already in use.")

    if errors:
        return None, errors

    patient = repository.create_patient(
        db,
        patient_identifier=patient_identifier or None,
        first_name=first_name.strip(),
        last_name=last_name.strip(),
        date_of_birth=date_of_birth,
        gender=gender,
        phone_number=phone_number.strip() or None,
        email=email.strip() or None,
        emergency_contact_phone=emergency_contact_phone.strip() or None,
        insurance_provider=insurance_provider.strip() or None,
    )
    return patient, []


def update_patient(db: Session, role: str, patient: Patient, **fields) -> tuple[Optional[Patient], list[str]]:
    if role not in ("ADMIN",):
        raise PermissionError_("Only ADMIN users can edit patients.")

    merged = {
        "first_name": fields.get("first_name", patient.first_name),
        "last_name": fields.get("last_name", patient.last_name),
        "date_of_birth": fields.get("date_of_birth", patient.date_of_birth),
        "gender": fields.get("gender", patient.gender),
        "email": fields.get("email", patient.email) or "",
    }
    errors = validate_patient_form(**merged)
    if errors:
        return None, errors

    updated = repository.update_patient(db, patient, **fields)
    return updated, []


def archive_patient(db: Session, role: str, patient: Patient) -> Patient:
    if role not in ("ADMIN",):
        raise PermissionError_("Only ADMIN users can archive patients.")
    return repository.archive_patient(db, patient)


def reactivate_patient(db: Session, role: str, patient: Patient) -> Patient:
    if role not in ("ADMIN",):
        raise PermissionError_("Only ADMIN users can reactivate patients.")
    return repository.reactivate_patient(db, patient)


def patient_display_age(patient: Patient) -> int:
    return calculate_age(patient.date_of_birth)
