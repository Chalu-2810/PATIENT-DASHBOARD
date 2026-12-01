from datetime import date

import pytest

from services.patient_service import (
    PermissionError_, archive_patient, create_patient, get_visible_patient,
    list_visible_patients, update_patient,
)


def test_admin_can_create_patient(db_session):
    patient, errors = create_patient(
        db_session, role="ADMIN", first_name="New", last_name="Patient",
        date_of_birth=date(1995, 1, 1), gender="Female",
    )
    assert errors == []
    assert patient is not None
    assert patient.patient_identifier.startswith("PT-")


def test_doctor_cannot_create_patient(db_session):
    with pytest.raises(PermissionError_):
        create_patient(
            db_session, role="DOCTOR", first_name="Should", last_name="Fail",
            date_of_birth=date(1995, 1, 1), gender="Female",
        )


def test_patient_role_cannot_create_patient(db_session):
    with pytest.raises(PermissionError_):
        create_patient(
            db_session, role="PATIENT", first_name="Should", last_name="Fail",
            date_of_birth=date(1995, 1, 1), gender="Female",
        )


def test_create_patient_validates_missing_fields(db_session):
    patient, errors = create_patient(
        db_session, role="ADMIN", first_name="", last_name="",
        date_of_birth=None, gender="",
    )
    assert patient is None
    assert len(errors) > 0


def test_create_patient_rejects_future_dob(db_session):
    patient, errors = create_patient(
        db_session, role="ADMIN", first_name="Future", last_name="Baby",
        date_of_birth=date(2099, 1, 1), gender="Female",
    )
    assert patient is None
    assert any("future" in e.lower() for e in errors)


def test_admin_can_update_patient(db_session, make_patient):
    patient = make_patient()
    updated, errors = update_patient(db_session, role="ADMIN", patient=patient, insurance_provider="New Insurance")
    assert errors == []
    assert updated.insurance_provider == "New Insurance"


def test_doctor_cannot_update_patient(db_session, make_patient):
    patient = make_patient()
    with pytest.raises(PermissionError_):
        update_patient(db_session, role="DOCTOR", patient=patient, insurance_provider="Should Not Apply")


def test_admin_can_archive_patient(db_session, make_patient):
    patient = make_patient()
    archived = archive_patient(db_session, role="ADMIN", patient=patient)
    assert archived.is_active is False


def test_patient_role_cannot_archive(db_session, make_patient):
    patient = make_patient()
    with pytest.raises(PermissionError_):
        archive_patient(db_session, role="PATIENT", patient=patient)


def test_archived_patient_excluded_from_default_list(db_session, make_patient):
    patient = make_patient()
    archive_patient(db_session, role="ADMIN", patient=patient)
    visible = list_visible_patients(db_session, role="ADMIN", user_patient_id=None)
    assert all(p.id != patient.id for p in visible)


def test_patient_role_sees_only_own_record(db_session, make_patient):
    own_patient = make_patient(first_name="Own", patient_identifier="PT-OWN")
    other_patient = make_patient(first_name="Other", patient_identifier="PT-OTHER")

    visible = list_visible_patients(db_session, role="PATIENT", user_patient_id=own_patient.id)
    assert len(visible) == 1
    assert visible[0].id == own_patient.id

    blocked = get_visible_patient(db_session, role="PATIENT", user_patient_id=own_patient.id, patient_id=other_patient.id)
    assert blocked is None

    allowed = get_visible_patient(db_session, role="PATIENT", user_patient_id=own_patient.id, patient_id=own_patient.id)
    assert allowed is not None


def test_search_matches_first_last_and_identifier(db_session, make_patient):
    make_patient(first_name="Alice", last_name="Walker", patient_identifier="PT-00001")
    make_patient(first_name="Bob", last_name="Walker", patient_identifier="PT-00002")
    make_patient(first_name="Carol", last_name="Smith", patient_identifier="PT-00003")

    by_first = list_visible_patients(db_session, role="ADMIN", user_patient_id=None, search="alice")
    assert len(by_first) == 1 and by_first[0].first_name == "Alice"

    by_last = list_visible_patients(db_session, role="ADMIN", user_patient_id=None, search="WALKER")
    assert len(by_last) == 2

    by_id = list_visible_patients(db_session, role="ADMIN", user_patient_id=None, search="PT-00003")
    assert len(by_id) == 1 and by_id[0].first_name == "Carol"

    no_match = list_visible_patients(db_session, role="ADMIN", user_patient_id=None, search="zzznomatch")
    assert no_match == []
