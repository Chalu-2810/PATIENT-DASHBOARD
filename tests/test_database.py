from database.repository import list_patients
from database.seed import database_has_data, seed_database


def test_database_initializes_empty(db_session):
    assert database_has_data(db_session) is False


def test_seed_creates_patients_and_related_data(db_session):
    seeded = seed_database(db_session)
    assert seeded is True
    assert database_has_data(db_session) is True
    patients = list_patients(db_session)
    assert len(patients) >= 15


def test_seed_is_idempotent(db_session):
    seed_database(db_session)
    count_after_first = len(list_patients(db_session))
    result = seed_database(db_session)  # should no-op, not duplicate
    assert result is False
    assert len(list_patients(db_session)) == count_after_first


def test_patient_vitals_relationship(db_session, make_patient, make_vital):
    patient = make_patient()
    make_vital(patient, systolic_bp=130)
    make_vital(patient, systolic_bp=125)
    db_session.refresh(patient)
    assert len(patient.vitals) == 2


def test_patient_medical_records_relationship(db_session, make_patient, make_diagnosis):
    patient = make_patient()
    make_diagnosis(patient)
    db_session.refresh(patient)
    assert len(patient.medical_records) == 1


def test_patient_lab_results_relationship(db_session, make_patient, make_lab):
    patient = make_patient()
    make_lab(patient)
    db_session.refresh(patient)
    assert len(patient.lab_results) == 1


def test_cascade_delete_removes_children(db_session, make_patient, make_vital, make_diagnosis, make_lab):
    from database.models import LabResult, MedicalRecord, Vital

    patient = make_patient()
    vital = make_vital(patient)
    record = make_diagnosis(patient)
    lab = make_lab(patient)
    vital_id, record_id, lab_id = vital.id, record.id, lab.id

    db_session.delete(patient)
    db_session.commit()

    assert db_session.query(Vital).filter(Vital.id == vital_id).first() is None
    assert db_session.query(MedicalRecord).filter(MedicalRecord.id == record_id).first() is None
    assert db_session.query(LabResult).filter(LabResult.id == lab_id).first() is None
