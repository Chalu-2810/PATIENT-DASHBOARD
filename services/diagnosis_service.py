from sqlalchemy.orm import Session

from database import repository


def get_diagnosis_history(db: Session, patient_id: int) -> list[dict]:
    records = repository.get_medical_records_for_patient(db, patient_id)
    return [
        {
            "id": r.id,
            "name": r.diagnosis_name,
            "description": r.description,
            "status": r.status,
            "date": r.recorded_date,
            "provider": r.provider_name,
        }
        for r in records
        if r.record_type == "diagnosis"
    ]
