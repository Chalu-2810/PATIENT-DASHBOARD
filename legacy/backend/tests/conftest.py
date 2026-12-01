"""
Test configuration.

- Uses TEST_DATABASE_URL (patient_dashboard_test), never the dev DATABASE_URL.
- Credentials come from .env via Settings, nothing hardcoded here.
- Each test runs inside its own transaction that is rolled back afterward,
  so tests never pollute each other and the test DB ends each run exactly
  as empty as it started - the dev database (and its seed data) is never
  touched by this suite at all.
"""
import os
from datetime import date, datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.config import get_settings
from app.core.security import create_access_token, hash_password
from app.db.base_class import Base
from app.db.session import get_db
from app.main import app
from app.models.lab_result import LabResult
from app.models.medical_record import MedicalRecord
from app.models.patient import Patient
from app.models.user import User, UserRole
from app.models.vital import Vital

settings = get_settings()

TEST_DATABASE_URL = os.environ.get("TEST_DATABASE_URL") or settings.TEST_DATABASE_URL
if not TEST_DATABASE_URL:
    raise RuntimeError(
        "TEST_DATABASE_URL is not set (checked env var and .env). "
        "Refusing to guess a database to run destructive test schema operations against."
    )
if "patient_dashboard_test" not in TEST_DATABASE_URL:
    # Cheap but important safety check: never let this suite accidentally
    # run create_all/drop_all against the dev or prod database because of
    # a misconfigured .env.
    raise RuntimeError(
        f"TEST_DATABASE_URL ({TEST_DATABASE_URL}) does not look like the test database. Refusing to run."
    )

engine = create_engine(TEST_DATABASE_URL)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="session", autouse=True)
def _test_schema():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture()
def db_session():
    """
    Wraps each test in an outer transaction + a nested SAVEPOINT, and
    restarts the SAVEPOINT every time the session under test commits.

    This is necessary (not just belt-and-suspenders): a naive
    "connection.begin() + session bound to it + rollback at teardown"
    setup does NOT isolate tests, because calling session.commit() inside
    application code (e.g. crud/patient.py) ends the outer transaction
    immediately - the teardown rollback then has nothing left to roll
    back, and every "isolated" test actually leaves permanent rows in
    patient_dashboard_test. Caught this while building the fixture and
    verified it against the officially documented SQLAlchemy pattern for
    joining a Session into an external transaction for test suites.
    """
    from sqlalchemy import event

    connection = engine.connect()
    outer_transaction = connection.begin()
    session = TestingSessionLocal(bind=connection)
    session.begin_nested()

    @event.listens_for(session, "after_transaction_end")
    def _restart_savepoint(sess, trans):
        if trans.nested and not trans._parent.nested:
            sess.begin_nested()

    try:
        yield session
    finally:
        session.close()
        outer_transaction.rollback()
        connection.close()


@pytest.fixture()
def client(db_session):
    def _override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = _override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


# ---------------------------------------------------------------------------
# Data factories
# ---------------------------------------------------------------------------

@pytest.fixture()
def make_user(db_session):
    def _make(email="provider@techcare-test.dev", role=UserRole.PROVIDER, password="TestPass123!", is_active=True):
        user = User(
            name="Test User",
            email=email,
            password_hash=hash_password(password),
            role=role,
            is_active=is_active,
        )
        db_session.add(user)
        db_session.commit()
        db_session.refresh(user)
        return user, password

    return _make


@pytest.fixture()
def auth_headers():
    def _headers(user):
        token = create_access_token(subject=str(user.id), role=user.role.value)
        return {"Authorization": f"Bearer {token}"}

    return _headers


@pytest.fixture()
def make_patient(db_session):
    def _make(**overrides):
        defaults = dict(
            patient_identifier=overrides.pop("patient_identifier", f"PT-TEST-{os.urandom(4).hex()}"),
            first_name="Jane",
            last_name="Doe",
            date_of_birth=date(1990, 5, 1),
            gender="Female",
            phone_number="555-0100",
            emergency_contact_phone="555-0199",
            insurance_provider="Test Insurance Co",
            status="active",
        )
        defaults.update(overrides)
        patient = Patient(**defaults)
        db_session.add(patient)
        db_session.commit()
        db_session.refresh(patient)
        return patient

    return _make


@pytest.fixture()
def make_vital(db_session):
    def _make(patient, **overrides):
        defaults = dict(
            patient_id=patient.id,
            recorded_at=datetime.now(timezone.utc) - timedelta(days=30),
            systolic_bp=118,
            diastolic_bp=76,
            heart_rate=72,
            respiratory_rate=16,
            temperature=98.6,
            oxygen_saturation=98,
            weight=150.0,
            height=66.0,
        )
        defaults.update(overrides)
        vital = Vital(**defaults)
        db_session.add(vital)
        db_session.commit()
        db_session.refresh(vital)
        return vital

    return _make


@pytest.fixture()
def make_medical_record(db_session):
    def _make(patient, **overrides):
        defaults = dict(patient_id=patient.id, record_type="note", content="Test note content")
        defaults.update(overrides)
        record = MedicalRecord(**defaults)
        db_session.add(record)
        db_session.commit()
        db_session.refresh(record)
        return record

    return _make


@pytest.fixture()
def make_lab_result(db_session):
    def _make(patient, **overrides):
        defaults = dict(
            patient_id=patient.id,
            test_name="Complete Blood Count",
            result="Normal",
            unit="",
            reference_range="4.5-11.0 x10^9/L",
            status="completed",
            recorded_date=date.today(),
        )
        defaults.update(overrides)
        lab = LabResult(**defaults)
        db_session.add(lab)
        db_session.commit()
        db_session.refresh(lab)
        return lab

    return _make
