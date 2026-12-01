from app.models.user import UserRole


def test_provider_can_read_patients(client, make_user, auth_headers, make_patient):
    user, _ = make_user(email="provider.read@techcare-test.dev", role=UserRole.PROVIDER)
    make_patient()

    response = client.get("/api/v1/patients", headers=auth_headers(user))
    assert response.status_code == 200


def test_provider_can_create_patient(client, make_user, auth_headers):
    user, _ = make_user(email="provider.create@techcare-test.dev", role=UserRole.PROVIDER)

    response = client.post(
        "/api/v1/patients",
        headers=auth_headers(user),
        json={
            "first_name": "New",
            "last_name": "Patient",
            "date_of_birth": "1995-01-01",
            "gender": "Female",
        },
    )
    assert response.status_code == 201


def test_provider_can_update_patient(client, make_user, auth_headers, make_patient):
    user, _ = make_user(email="provider.update@techcare-test.dev", role=UserRole.PROVIDER)
    patient = make_patient()

    response = client.patch(
        f"/api/v1/patients/{patient.id}",
        headers=auth_headers(user),
        json={"insurance_provider": "New Insurance"},
    )
    assert response.status_code == 200
    assert response.json()["insurance_provider"] == "New Insurance"


def test_provider_can_archive_patient(client, make_user, auth_headers, make_patient):
    user, _ = make_user(email="provider.archive@techcare-test.dev", role=UserRole.PROVIDER)
    patient = make_patient()

    response = client.delete(f"/api/v1/patients/{patient.id}", headers=auth_headers(user))
    assert response.status_code == 200
    assert response.json()["status"] == "archived"


def test_patient_role_can_read_patients(client, make_user, auth_headers, make_patient):
    user, _ = make_user(email="patient.read@techcare-test.dev", role=UserRole.PATIENT)
    make_patient()

    response = client.get("/api/v1/patients", headers=auth_headers(user))
    assert response.status_code == 200


def test_patient_role_cannot_create_patient(client, make_user, auth_headers):
    user, _ = make_user(email="patient.create@techcare-test.dev", role=UserRole.PATIENT)

    response = client.post(
        "/api/v1/patients",
        headers=auth_headers(user),
        json={
            "first_name": "Should",
            "last_name": "Fail",
            "date_of_birth": "1995-01-01",
            "gender": "Female",
        },
    )
    assert response.status_code == 403


def test_patient_role_cannot_update_patient(client, make_user, auth_headers, make_patient):
    user, _ = make_user(email="patient.update@techcare-test.dev", role=UserRole.PATIENT)
    patient = make_patient()

    response = client.patch(
        f"/api/v1/patients/{patient.id}",
        headers=auth_headers(user),
        json={"insurance_provider": "Should Not Apply"},
    )
    assert response.status_code == 403


def test_patient_role_cannot_archive_patient(client, make_user, auth_headers, make_patient):
    user, _ = make_user(email="patient.archive@techcare-test.dev", role=UserRole.PATIENT)
    patient = make_patient()

    response = client.delete(f"/api/v1/patients/{patient.id}", headers=auth_headers(user))
    assert response.status_code == 403
