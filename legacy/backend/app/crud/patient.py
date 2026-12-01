from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.lab_result import LabResult
from app.models.medical_record import MedicalRecord
from app.models.patient import Patient
from app.models.vital import Vital
from app.schemas.patient import PatientCreate, PatientUpdate


def _next_patient_identifier(db: Session) -> str:
    count = db.query(func.count(Patient.id)).scalar() or 0
    return f"PT-{count + 1:05d}"


def list_patients(db: Session, skip: int = 0, limit: int = 100, include_archived: bool = False):
    query = db.query(Patient)
    if not include_archived:
        query = query.filter(Patient.status != "archived")
    return query.order_by(Patient.last_name, Patient.first_name).offset(skip).limit(limit).all()


def get_patient(db: Session, patient_id: int) -> Patient | None:
    return db.query(Patient).filter(Patient.id == patient_id).first()


def create_patient(db: Session, data: PatientCreate) -> Patient:
    identifier = data.patient_identifier or _next_patient_identifier(db)
    patient = Patient(**{**data.model_dump(exclude={"patient_identifier"}), "patient_identifier": identifier})
    db.add(patient)
    db.commit()
    db.refresh(patient)
    return patient


def update_patient(db: Session, patient: Patient, data: PatientUpdate) -> Patient:
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(patient, field, value)
    db.commit()
    db.refresh(patient)
    return patient


def archive_patient(db: Session, patient: Patient) -> Patient:
    """Soft-delete: the DELETE endpoint archives rather than hard-deletes,
    per the instruction to prefer archive/soft-delete for this data model
    (patient records shouldn't vanish for audit/compliance reasons)."""
    patient.status = "archived"
    db.commit()
    db.refresh(patient)
    return patient


def get_vitals_for_patient(db: Session, patient_id: int):
    return (
        db.query(Vital)
        .filter(Vital.patient_id == patient_id)
        .order_by(Vital.recorded_at.asc())
        .all()
    )


def get_medical_records_for_patient(db: Session, patient_id: int):
    return (
        db.query(MedicalRecord)
        .filter(MedicalRecord.patient_id == patient_id)
        .order_by(MedicalRecord.created_at.desc())
        .all()
    )


def get_lab_results_for_patient(db: Session, patient_id: int):
    return (
        db.query(LabResult)
        .filter(LabResult.patient_id == patient_id)
        .order_by(LabResult.recorded_date.desc())
        .all()
    )
