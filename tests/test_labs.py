from services.laboratory_service import get_lab_results
from utils.clinical_ranges import lab_status


def test_lab_status_normal():
    assert lab_status(85, 70, 100) == "Normal"


def test_lab_status_high():
    assert lab_status(105, 70, 100) == "High"


def test_lab_status_low():
    assert lab_status(60, 70, 100) == "Low"


def test_lab_status_critical_high():
    # band width = 30, >50% above high (100 + 16 = 116) should be Critical
    assert lab_status(120, 70, 100) == "Critical"


def test_lab_status_critical_low():
    assert lab_status(40, 70, 100) == "Critical"


def test_lab_status_unknown_when_missing_data():
    assert lab_status(None, 70, 100) == "Unknown"
    assert lab_status(85, None, None) == "Unknown"


def test_get_lab_results_empty_state(db_session, make_patient):
    patient = make_patient()
    labs = get_lab_results(db_session, patient.id)
    assert labs == []


def test_get_lab_results_computes_status_from_stored_values(db_session, make_patient, make_lab):
    patient = make_patient()
    make_lab(patient, test_name="Glucose", result_value=180, reference_low=70, reference_high=100)

    labs = get_lab_results(db_session, patient.id)
    assert len(labs) == 1
    assert labs[0]["status"] in ("High", "Critical")  # not a hardcoded label - computed from value vs range
