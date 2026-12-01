from sqlalchemy.orm import Session

from database import repository
from utils.clinical_ranges import lab_status


def get_lab_results(db: Session, patient_id: int) -> list[dict]:
    results = repository.get_lab_results_for_patient(db, patient_id)
    output = []
    for r in results:
        status = lab_status(r.result_value, r.reference_low, r.reference_high)
        reference_range = (
            f"{r.reference_low}-{r.reference_high}" if r.reference_low is not None else "—"
        )
        output.append({
            "id": r.id,
            "test_name": r.test_name,
            "result": r.result_value,
            "unit": r.unit or "",
            "reference_range": reference_range,
            "status": status,
            "date": r.recorded_date,
        })
    return output
