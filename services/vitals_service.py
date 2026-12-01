from sqlalchemy.orm import Session

from database import repository
from utils import clinical_ranges as ranges


def get_vitals_with_levels(db: Session, patient_id: int) -> list[dict]:
    """Returns vitals ordered oldest -> newest, each annotated with a
    computed level (Normal/Higher/Lower than Average) per vital sign -
    mirrors what the original project's Pydantic VitalOut computed fields
    did, just computed here instead of in a response schema."""
    vitals = repository.get_vitals_for_patient(db, patient_id)
    result = []
    for v in vitals:
        result.append({
            "id": v.id,
            "recorded_at": v.recorded_at,
            "systolic_bp": v.systolic_bp,
            "diastolic_bp": v.diastolic_bp,
            "heart_rate": v.heart_rate,
            "respiratory_rate": v.respiratory_rate,
            "temperature": v.temperature,
            "oxygen_saturation": v.oxygen_saturation,
            "systolic_level": ranges.systolic_level(v.systolic_bp),
            "diastolic_level": ranges.diastolic_level(v.diastolic_bp),
            "heart_rate_level": ranges.heart_rate_level(v.heart_rate),
            "respiratory_rate_level": ranges.respiratory_rate_level(v.respiratory_rate),
            "temperature_level": ranges.temperature_level(v.temperature),
            "oxygen_saturation_level": ranges.oxygen_saturation_level(v.oxygen_saturation),
        })
    return result


def get_latest_vital(db: Session, patient_id: int) -> dict | None:
    vitals = get_vitals_with_levels(db, patient_id)
    return vitals[-1] if vitals else None
