from app.core.security import create_access_token
from app.models.user import UserRole


def test_valid_login_returns_token_and_user_info(client, make_user):
    user, password = make_user(email="valid.login@techcare-test.dev", role=UserRole.PROVIDER)

    response = client.post(
        "/api/v1/auth/login", json={"email": user.email, "password": password}
    )

    assert response.status_code == 200
    body = response.json()
    assert body["token_type"] == "bearer"
    assert isinstance(body["access_token"], str) and len(body["access_token"]) > 20
    assert body["user"]["email"] == user.email
    assert body["user"]["role"] == "PROVIDER"
    assert body["user"]["id"] == user.id


def test_invalid_password_returns_401(client, make_user):
    user, _real_password = make_user(email="wrongpass@techcare-test.dev")

    response = client.post(
        "/api/v1/auth/login", json={"email": user.email, "password": "definitely-wrong"}
    )

    assert response.status_code == 401


def test_unknown_email_returns_401(client):
    response = client.post(
        "/api/v1/auth/login",
        json={"email": "nobody-registered@techcare-test.dev", "password": "whatever123"},
    )

    assert response.status_code == 401


def test_invalid_credentials_do_not_reveal_whether_email_exists(client, make_user):
    user, _real_password = make_user(email="enumeration-check@techcare-test.dev")

    wrong_password_response = client.post(
        "/api/v1/auth/login", json={"email": user.email, "password": "wrong"}
    )
    unknown_email_response = client.post(
        "/api/v1/auth/login",
        json={"email": "does-not-exist@techcare-test.dev", "password": "wrong"},
    )

    # Same status AND same message for both cases - a response that
    # differed here would let an attacker enumerate valid emails.
    assert wrong_password_response.status_code == unknown_email_response.status_code == 401
    assert wrong_password_response.json()["detail"] == unknown_email_response.json()["detail"]


def test_protected_endpoint_without_token_returns_401(client):
    response = client.get("/api/v1/patients")
    assert response.status_code == 401


def test_protected_endpoint_with_malformed_token_returns_401(client):
    response = client.get(
        "/api/v1/patients", headers={"Authorization": "Bearer not-a-real-jwt-at-all"}
    )
    assert response.status_code == 401


def test_protected_endpoint_with_expired_token_returns_401(client, make_user):
    user, _password = make_user(email="expired-token@techcare-test.dev")
    # Negative expiry -> token is already expired the moment it's created.
    expired_token = create_access_token(subject=str(user.id), role=user.role.value, expires_minutes=-1)

    response = client.get(
        "/api/v1/patients", headers={"Authorization": f"Bearer {expired_token}"}
    )

    assert response.status_code == 401


def test_me_endpoint_returns_correct_authenticated_user(client, make_user, auth_headers):
    user, _password = make_user(email="me-endpoint@techcare-test.dev", role=UserRole.ADMIN)

    response = client.get("/api/v1/auth/me", headers=auth_headers(user))

    assert response.status_code == 200
    body = response.json()
    assert body["email"] == user.email
    assert body["role"] == "ADMIN"


def test_inactive_user_cannot_log_in(client, make_user):
    user, password = make_user(email="inactive@techcare-test.dev", is_active=False)

    response = client.post(
        "/api/v1/auth/login", json={"email": user.email, "password": password}
    )

    assert response.status_code == 403
