from sqlalchemy.orm import Session

from database import repository
from utils.clinical_ranges import systolic_level
from utils.formatting import calculate_age


def get_summary_stats(db: Session) -> dict:
    active_count = repository.count_active_patients(db)
    gender_dist = repository.gender_distribution(db)

    dobs = repository.all_active_patients_with_dob(db)
    ages = [calculate_age(d) for d in dobs]
    average_age = round(sum(ages) / len(ages), 1) if ages else 0

    latest_vitals = repository.latest_vital_per_patient(db)
    elevated_bp_count = sum(
        1 for v in latest_vitals if v.systolic_bp and systolic_level(v.systolic_bp) == "Higher than Average"
    )

    common_dx = repository.common_diagnoses(db, limit=5)

    return {
        "active_patients": active_count,
        "gender_distribution": gender_dist,
        "average_age": average_age,
        "elevated_bp_count": elevated_bp_count,
        "common_diagnoses": common_dx,
        "age_list": ages,
    }
