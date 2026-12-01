import json

from sqlalchemy import text

from app.models.lab_result import LabResult
from app.models.medical_record import MedicalRecord
from app.models.vital import Vital


def test_patient_vitals_relationship(db_session, make_patient, make_vital):
    patient = make_patient()
    make_vital(patient, systolic_bp=130)
    make_vital(patient, systolic_bp=125)

    db_session.refresh(patient)
    assert len(patient.vitals) == 2
    assert all(v.patient_id == patient.id for v in patient.vitals)


def test_patient_medical_records_relationship(db_session, make_patient, make_medical_record):
    patient = make_patient()
    make_medical_record(patient)

    db_session.refresh(patient)
    assert len(patient.medical_records) == 1
    assert patient.medical_records[0].patient_id == patient.id


def test_patient_lab_results_relationship(db_session, make_patient, make_lab_result):
    patient = make_patient()
    make_lab_result(patient)

    db_session.refresh(patient)
    assert len(patient.lab_results) == 1
    assert patient.lab_results[0].patient_id == patient.id


def test_diagnosis_json_stored_and_parsed_correctly(client, make_user, auth_headers, make_patient, make_medical_record):
    from app.models.user import UserRole

    user, _ = make_user(email="diagnosis.parse@techcare-test.dev", role=UserRole.PROVIDER)
    patient = make_patient()
    make_medical_record(
        patient,
        record_type="diagnosis",
        content=json.dumps({"name": "Hypertension", "description": "High blood pressure", "status": "Under Observation"}),
    )

    response = client.get(f"/api/v1/patients/{patient.id}/medical-records", headers=auth_headers(user))

    assert response.status_code == 200
    record = response.json()[0]
    assert record["diagnosis"] == {
        "name": "Hypertension",
        "description": "High blood pressure",
        "status": "Under Observation",
    }


def test_non_diagnosis_record_has_null_diagnosis_field(client, make_user, auth_headers, make_patient, make_medical_record):
    from app.models.user import UserRole

    user, _ = make_user(email="non-diagnosis.parse@techcare-test.dev", role=UserRole.PROVIDER)
    patient = make_patient()
    make_medical_record(patient, record_type="note", content="Just a plain note, not JSON.")

    response = client.get(f"/api/v1/patients/{patient.id}/medical-records", headers=auth_headers(user))

    record = response.json()[0]
    assert record["diagnosis"] is None
    assert record["content"] == "Just a plain note, not JSON."


def test_foreign_key_constraint_rejects_orphan_vital(db_session):
    """A vital can't reference a patient_id that doesn't exist - proves the
    FK constraint is real, not just declared in the ORM."""
    from sqlalchemy.exc import IntegrityError

    orphan_vital = Vital(
        patient_id=9999999,  # does not exist
        recorded_at="2024-01-01T00:00:00Z",
        systolic_bp=120,
    )
    db_session.add(orphan_vital)
    try:
        db_session.commit()
        assert False, "Expected IntegrityError for an orphaned foreign key, but commit succeeded"
    except IntegrityError:
        db_session.rollback()


def test_db_level_cascade_delete_removes_children(db_session, make_patient, make_vital, make_medical_record, make_lab_result):
    """Deletes the patient with raw SQL (bypassing the ORM's own cascade
    logic entirely) to prove the cascade is enforced by the database's
    FK constraint (ondelete=CASCADE), not just SQLAlchemy's ORM-level
    cascade="all, delete-orphan"."""
    patient = make_patient()
    vital = make_vital(patient)
    record = make_medical_record(patient)
    lab = make_lab_result(patient)

    # Captured before the delete: afterward these ORM objects are expired
    # and their rows gone, so touching .id on them would itself trigger a
    # refresh-from-DB that fails with ObjectDeletedError.
    patient_id, vital_id, record_id, lab_id = patient.id, vital.id, record.id, lab.id

    db_session.execute(text("DELETE FROM patients WHERE id = :pid"), {"pid": patient_id})
    db_session.commit()

    assert db_session.query(Vital).filter(Vital.id == vital_id).first() is None
    assert db_session.query(MedicalRecord).filter(MedicalRecord.id == record_id).first() is None
    assert db_session.query(LabResult).filter(LabResult.id == lab_id).first() is None


def test_email_uniqueness_constraint(db_session, make_user):
    from sqlalchemy.exc import IntegrityError

    make_user(email="duplicate@techcare-test.dev")
    try:
        make_user(email="duplicate@techcare-test.dev")
        assert False, "Expected IntegrityError for duplicate email"
    except IntegrityError:
        db_session.rollback()


def test_patient_identifier_uniqueness_constraint(db_session, make_patient):
    from sqlalchemy.exc import IntegrityError

    make_patient(patient_identifier="PT-DUPLICATE")
    try:
        make_patient(patient_identifier="PT-DUPLICATE")
        assert False, "Expected IntegrityError for duplicate patient_identifier"
    except IntegrityError:
        db_session.rollback()
