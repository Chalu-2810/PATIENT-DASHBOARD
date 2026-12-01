from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, require_roles
from app.crud import patient as patient_crud
from app.db.session import get_db
from app.models.user import User
from app.schemas.lab_result import LabResultOut
from app.schemas.medical_record import MedicalRecordOut
from app.schemas.patient import PatientCreate, PatientDetail, PatientSummary, PatientUpdate
from app.schemas.vital import VitalOut

router = APIRouter(prefix="/patients", tags=["patients"])

# Write access (create/update/archive) is restricted to staff-side roles.
# Read access is open to any authenticated user. There's no patient<->user
# linkage field in the current schema (not specified in the Phase 1 spec),
# so a PATIENT-role account scoped to "only their own record" isn't
# implemented yet - flagged as a real gap for Phase 2, not silently
# treated as solved.
WRITE_ROLES = ("ADMIN", "PROVIDER", "STAFF")


def _get_patient_or_404(db: Session, patient_id: int):
    patient = patient_crud.get_patient(db, patient_id)
    if patient is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Patient not found")
    return patient


@router.get("", response_model=list[PatientSummary])
def list_patients(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return patient_crud.list_patients(db, skip=skip, limit=limit)


@router.get("/{patient_id}", response_model=PatientDetail)
def get_patient(
    patient_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return _get_patient_or_404(db, patient_id)


@router.post("", response_model=PatientDetail, status_code=status.HTTP_201_CREATED)
def create_patient(
    payload: PatientCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(*WRITE_ROLES)),
):
    return patient_crud.create_patient(db, payload)


@router.patch("/{patient_id}", response_model=PatientDetail)
def update_patient(
    patient_id: int,
    payload: PatientUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(*WRITE_ROLES)),
):
    patient = _get_patient_or_404(db, patient_id)
    return patient_crud.update_patient(db, patient, payload)


@router.delete("/{patient_id}", response_model=PatientDetail)
def archive_patient(
    patient_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(*WRITE_ROLES)),
):
    """Soft-delete (archive) rather than a hard row delete - see
    crud/patient.py for rationale."""
    patient = _get_patient_or_404(db, patient_id)
    return patient_crud.archive_patient(db, patient)


@router.get("/{patient_id}/vitals", response_model=list[VitalOut])
def get_patient_vitals(
    patient_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    _get_patient_or_404(db, patient_id)
    return patient_crud.get_vitals_for_patient(db, patient_id)


@router.get("/{patient_id}/medical-records", response_model=list[MedicalRecordOut])
def get_patient_medical_records(
    patient_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    _get_patient_or_404(db, patient_id)
    return patient_crud.get_medical_records_for_patient(db, patient_id)


@router.get("/{patient_id}/labs", response_model=list[LabResultOut])
def get_patient_labs(
    patient_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    _get_patient_or_404(db, patient_id)
    return patient_crud.get_lab_results_for_patient(db, patient_id)
