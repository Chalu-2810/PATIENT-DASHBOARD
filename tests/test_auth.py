from auth.authentication import authenticate
from database.models import UserRole


def test_valid_login(db_session, make_user):
    user, password = make_user(email="valid@test.dev", role=UserRole.DOCTOR)
    result = authenticate(db_session, user.email, password)
    assert result.success is True
    assert result.user.id == user.id


def test_invalid_password(db_session, make_user):
    user, _password = make_user(email="wrongpass@test.dev")
    result = authenticate(db_session, user.email, "not-the-real-password")
    assert result.success is False


def test_unknown_user(db_session):
    result = authenticate(db_session, "nobody@test.dev", "whatever123")
    assert result.success is False


def test_login_does_not_reveal_whether_email_exists(db_session, make_user):
    user, _password = make_user(email="enum-check@test.dev")
    wrong_password_result = authenticate(db_session, user.email, "wrong")
    unknown_email_result = authenticate(db_session, "doesnotexist@test.dev", "wrong")
    assert wrong_password_result.error == unknown_email_result.error


def test_inactive_user_cannot_log_in(db_session, make_user):
    user, password = make_user(email="inactive@test.dev", is_active=False)
    result = authenticate(db_session, user.email, password)
    assert result.success is False
    assert "deactivated" in result.error.lower()


def test_empty_credentials_rejected(db_session):
    result = authenticate(db_session, "", "")
    assert result.success is False
