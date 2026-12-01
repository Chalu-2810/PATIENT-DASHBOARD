from datetime import date, datetime, timezone

from app.models.user import UserRole


def _provider_headers(make_user, auth_headers, email="patients.provider@techcare-test.dev"):
    user, _ = make_user(email=email, role=UserRole.PROVIDER)
    return auth_headers(user)


def test_list_patients(client, make_user, auth_headers, make_patient):
    headers = _provider_headers(make_user, auth_headers)
    make_patient(first_name="Alice")
    make_patient(first_name="Bob")

    response = client.get("/api/v1/patients", headers=headers)

    assert response.status_code == 200
    body = response.json()
    assert len(body) == 2
    names = {p["first_name"] for p in body}
    assert names == {"Alice", "Bob"}


def test_list_patients_excludes_archived_by_default(client, make_user, auth_headers, make_patient):
    headers = _provider_headers(make_user, auth_headers)
    make_patient(first_name="Active", status="active")
    make_patient(first_name="Archived", status="archived")

    response = client.get("/api/v1/patients", headers=headers)

    names = {p["first_name"] for p in response.json()}
    assert names == {"Active"}


def test_get_patient_by_id_includes_computed_age(client, make_user, auth_headers, make_patient):
    headers = _provider_headers(make_user, auth_headers)
    patient = make_patient(date_of_birth=date(1990, 1, 1))

    response = client.get(f"/api/v1/patients/{patient.id}", headers=headers)

    assert response.status_code == 200
    body = response.json()
    today = date.today()
    expected_age = today.year - 1990 - ((today.month, today.day) < (1, 1))
    assert body["age"] == expected_age


def test_get_nonexistent_patient_returns_404(client, make_user, auth_headers):
    headers = _provider_headers(make_user, auth_headers)
    response = client.get("/api/v1/patients/999999", headers=headers)
    assert response.status_code == 404


def test_get_vitals_for_nonexistent_patient_returns_404(client, make_user, auth_headers):
    headers = _provider_headers(make_user, auth_headers)
    response = client.get("/api/v1/patients/999999/vitals", headers=headers)
    assert response.status_code == 404


def test_get_medical_records_for_nonexistent_patient_returns_404(client, make_user, auth_headers):
    headers = _provider_headers(make_user, auth_headers)
    response = client.get("/api/v1/patients/999999/medical-records", headers=headers)
    assert response.status_code == 404


def test_get_labs_for_nonexistent_patient_returns_404(client, make_user, auth_headers):
    headers = _provider_headers(make_user, auth_headers)
    response = client.get("/api/v1/patients/999999/labs", headers=headers)
    assert response.status_code == 404


def test_get_patient_vitals(client, make_user, auth_headers, make_patient, make_vital):
    headers = _provider_headers(make_user, auth_headers)
    patient = make_patient()
    make_vital(patient, systolic_bp=140)
    make_vital(patient, systolic_bp=110)

    response = client.get(f"/api/v1/patients/{patient.id}/vitals", headers=headers)

    assert response.status_code == 200
    body = response.json()
    assert len(body) == 2
    systolic_values = {v["systolic_bp"] for v in body}
    assert systolic_values == {140, 110}
    # Computed level field present and correct for at least the clearly-high reading
    high = next(v for v in body if v["systolic_bp"] == 140)
    assert high["systolic_level"] == "Higher than Average"


def test_get_patient_medical_records(client, make_user, auth_headers, make_patient, make_medical_record):
    headers = _provider_headers(make_user, auth_headers)
    patient = make_patient()
    make_medical_record(patient, record_type="note", content="Patient reports feeling well.")

    response = client.get(f"/api/v1/patients/{patient.id}/medical-records", headers=headers)

    assert response.status_code == 200
    assert response.json()[0]["content"] == "Patient reports feeling well."


def test_get_patient_labs(client, make_user, auth_headers, make_patient, make_lab_result):
    headers = _provider_headers(make_user, auth_headers)
    patient = make_patient()
    make_lab_result(patient, test_name="Blood Glucose", result="Elevated")

    response = client.get(f"/api/v1/patients/{patient.id}/labs", headers=headers)

    assert response.status_code == 200
    assert response.json()[0]["test_name"] == "Blood Glucose"


def test_create_patient_auto_generates_identifier(client, make_user, auth_headers, make_patient):
    headers = _provider_headers(make_user, auth_headers)
    make_patient()  # one existing patient, so next identifier should account for it

    response = client.post(
        "/api/v1/patients",
        headers=headers,
        json={
            "first_name": "Auto",
            "last_name": "Identifier",
            "date_of_birth": "1992-03-04",
            "gender": "Male",
        },
    )

    assert response.status_code == 201
    body = response.json()
    assert body["patient_identifier"].startswith("PT-")
    assert len(body["patient_identifier"]) == len("PT-00000")


def test_update_patient_changes_updated_at(client, make_user, auth_headers, make_patient):
    headers = _provider_headers(make_user, auth_headers)
    patient = make_patient()
    original_updated_at = patient.updated_at

    response = client.patch(
        f"/api/v1/patients/{patient.id}",
        headers=headers,
        json={"phone_number": "555-9999"},
    )

    assert response.status_code == 200
    new_updated_at = datetime.fromisoformat(response.json()["updated_at"])
    # Compare as aware datetimes; DB value may be naive depending on driver
    if original_updated_at.tzinfo is None:
        original_updated_at = original_updated_at.replace(tzinfo=timezone.utc)
    assert new_updated_at >= original_updated_at


def test_archive_patient_excludes_from_list_but_remains_retrievable(
    client, make_user, auth_headers, make_patient
):
    headers = _provider_headers(make_user, auth_headers)
    patient = make_patient()

    archive_response = client.delete(f"/api/v1/patients/{patient.id}", headers=headers)
    assert archive_response.status_code == 200
    assert archive_response.json()["status"] == "archived"

    list_response = client.get("/api/v1/patients", headers=headers)
    assert all(p["id"] != patient.id for p in list_response.json())

    direct_response = client.get(f"/api/v1/patients/{patient.id}", headers=headers)
    assert direct_response.status_code == 200
    assert direct_response.json()["status"] == "archived"
