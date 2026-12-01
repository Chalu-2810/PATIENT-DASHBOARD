from services.vitals_service import get_latest_vital, get_vitals_with_levels


def test_get_vitals_empty_state(db_session, make_patient):
    patient = make_patient()
    vitals = get_vitals_with_levels(db_session, patient.id)
    assert vitals == []
    assert get_latest_vital(db_session, patient.id) is None


def test_get_vitals_with_computed_levels(db_session, make_patient, make_vital):
    patient = make_patient()
    make_vital(patient, systolic_bp=140, diastolic_bp=70)  # high systolic

    vitals = get_vitals_with_levels(db_session, patient.id)
    assert len(vitals) == 1
    assert vitals[0]["systolic_level"] == "Higher than Average"
    assert vitals[0]["diastolic_level"] == "Normal"


def test_latest_vital_is_most_recent(db_session, make_patient, make_vital):
    from datetime import datetime, timedelta

    patient = make_patient()
    make_vital(patient, systolic_bp=110, recorded_at=datetime.now() - timedelta(days=60))
    make_vital(patient, systolic_bp=150, recorded_at=datetime.now() - timedelta(days=1))

    latest = get_latest_vital(db_session, patient.id)
    assert latest["systolic_bp"] == 150
