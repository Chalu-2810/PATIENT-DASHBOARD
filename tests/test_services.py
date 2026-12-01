from services.analytics_service import get_summary_stats
from services.diagnosis_service import get_diagnosis_history


def test_diagnosis_history_empty_state(db_session, make_patient):
    patient = make_patient()
    assert get_diagnosis_history(db_session, patient.id) == []


def test_diagnosis_history_returns_real_records(db_session, make_patient, make_diagnosis):
    patient = make_patient()
    make_diagnosis(patient, diagnosis_name="Asthma", status="Stable")

    history = get_diagnosis_history(db_session, patient.id)
    assert len(history) == 1
    assert history[0]["name"] == "Asthma"
    assert history[0]["status"] == "Stable"


def test_analytics_on_empty_database(db_session):
    stats = get_summary_stats(db_session)
    assert stats["active_patients"] == 0
    assert stats["average_age"] == 0
    assert stats["common_diagnoses"] == []


def test_analytics_reflects_real_data(db_session, make_patient, make_vital, make_diagnosis):
    p1 = make_patient(first_name="A", gender="Female", patient_identifier="PT-A")
    p2 = make_patient(first_name="B", gender="Male", patient_identifier="PT-B")
    make_vital(p1, systolic_bp=145)  # elevated
    make_vital(p2, systolic_bp=110)  # normal
    make_diagnosis(p1, diagnosis_name="Hypertension")
    make_diagnosis(p2, diagnosis_name="Hypertension")

    stats = get_summary_stats(db_session)
    assert stats["active_patients"] == 2
    assert stats["gender_distribution"] == {"Female": 1, "Male": 1}
    assert stats["elevated_bp_count"] == 1
    assert stats["common_diagnoses"][0] == ("Hypertension", 2)


def test_analytics_excludes_archived_patients(db_session, make_patient):
    from services.patient_service import archive_patient

    active = make_patient(first_name="Active", patient_identifier="PT-ACTIVE")
    archived = make_patient(first_name="Archived", patient_identifier="PT-ARCHIVED")
    archive_patient(db_session, role="ADMIN", patient=archived)

    stats = get_summary_stats(db_session)
    assert stats["active_patients"] == 1
