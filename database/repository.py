"""
Data-access layer. Every DB query in the application goes through here -
services call these functions rather than writing their own queries, so
there's exactly one place query logic lives (avoiding the "duplicated
database logic" pitfall called out in the spec).
"""
from datetime import date
from typing import Optional

from sqlalchemy import func
from sqlalchemy.orm import Session

from database.models import LabResult, MedicalRecord, Patient, User, Vital


# --- Users -------------------------------------------------------------

def get_user_by_email(db: Session, email: str) -> Optional[User]:
    return db.query(User).filter(func.lower(User.email) == email.strip().lower()).first()


def get_user(db: Session, user_id: int) -> Optional[User]:
    return db.query(User).filter(User.id == user_id).first()


# --- Patients ------------------------------------------------------------

def _next_patient_identifier(db: Session) -> str:
    count = db.query(func.count(Patient.id)).scalar() or 0
    return f"PT-{count + 1:05d}"


def list_patients(db: Session, include_archived: bool = False, search: str = "") -> list[Patient]:
    query = db.query(Patient)
    if not include_archived:
        query = query.filter(Patient.is_active.is_(True))

    search = (search or "").strip().lower()
    if search:
        like = f"%{search}%"
        query = query.filter(
            func.lower(Patient.first_name).like(like)
            | func.lower(Patient.last_name).like(like)
            | func.lower(Patient.patient_identifier).like(like)
            | func.lower(func.coalesce(Patient.email, "")).like(like)
        )

    return query.order_by(Patient.last_name, Patient.first_name).all()


def get_patient(db: Session, patient_id: int) -> Optional[Patient]:
    return db.query(Patient).filter(Patient.id == patient_id).first()


def patient_identifier_exists(db: Session, identifier: str, exclude_id: Optional[int] = None) -> bool:
    query = db.query(Patient).filter(Patient.patient_identifier == identifier)
    if exclude_id is not None:
        query = query.filter(Patient.id != exclude_id)
    return db.query(query.exists()).scalar()


def create_patient(db: Session, **fields) -> Patient:
    if not fields.get("patient_identifier"):
        fields["patient_identifier"] = _next_patient_identifier(db)
    patient = Patient(**fields)
    db.add(patient)
    db.commit()
    db.refresh(patient)
    return patient


def update_patient(db: Session, patient: Patient, **fields) -> Patient:
    for key, value in fields.items():
        if value is not None:
            setattr(patient, key, value)
    db.commit()
    db.refresh(patient)
    return patient


def archive_patient(db: Session, patient: Patient) -> Patient:
    patient.is_active = False
    db.commit()
    db.refresh(patient)
    return patient


def reactivate_patient(db: Session, patient: Patient) -> Patient:
    patient.is_active = True
    db.commit()
    db.refresh(patient)
    return patient


# --- Vitals -----------------------------------------------------------

def get_vitals_for_patient(db: Session, patient_id: int) -> list[Vital]:
    return (
        db.query(Vital)
        .filter(Vital.patient_id == patient_id)
        .order_by(Vital.recorded_at.asc())
        .all()
    )


def add_vital(db: Session, patient_id: int, **fields) -> Vital:
    vital = Vital(patient_id=patient_id, **fields)
    db.add(vital)
    db.commit()
    db.refresh(vital)
    return vital


# --- Medical records / diagnoses -----------------------------------------

def get_medical_records_for_patient(db: Session, patient_id: int) -> list[MedicalRecord]:
    return (
        db.query(MedicalRecord)
        .filter(MedicalRecord.patient_id == patient_id)
        .order_by(MedicalRecord.recorded_date.desc())
        .all()
    )


# --- Lab results ---------------------------------------------------------

def get_lab_results_for_patient(db: Session, patient_id: int) -> list[LabResult]:
    return (
        db.query(LabResult)
        .filter(LabResult.patient_id == patient_id)
        .order_by(LabResult.recorded_date.desc())
        .all()
    )


# --- Analytics -----------------------------------------------------------

def count_active_patients(db: Session) -> int:
    return db.query(func.count(Patient.id)).filter(Patient.is_active.is_(True)).scalar() or 0


def gender_distribution(db: Session) -> dict:
    rows = (
        db.query(Patient.gender, func.count(Patient.id))
        .filter(Patient.is_active.is_(True))
        .group_by(Patient.gender)
        .all()
    )
    return dict(rows)


def all_active_patients_with_dob(db: Session) -> list[date]:
    rows = db.query(Patient.date_of_birth).filter(Patient.is_active.is_(True)).all()
    return [r[0] for r in rows]


def common_diagnoses(db: Session, limit: int = 5) -> list[tuple[str, int]]:
    rows = (
        db.query(MedicalRecord.diagnosis_name, func.count(MedicalRecord.id))
        .filter(MedicalRecord.record_type == "diagnosis", MedicalRecord.diagnosis_name.isnot(None))
        .group_by(MedicalRecord.diagnosis_name)
        .order_by(func.count(MedicalRecord.id).desc())
        .limit(limit)
        .all()
    )
    return [(name, count) for name, count in rows]


def latest_vital_per_patient(db: Session) -> list[Vital]:
    """Used by analytics (e.g. 'patients with elevated BP right now') -
    one row per patient, their most recent vital reading."""
    subquery = (
        db.query(Vital.patient_id, func.max(Vital.recorded_at).label("max_recorded"))
        .group_by(Vital.patient_id)
        .subquery()
    )
    return (
        db.query(Vital)
        .join(
            subquery,
            (Vital.patient_id == subquery.c.patient_id) & (Vital.recorded_at == subquery.c.max_recorded),
        )
        .all()
    )
