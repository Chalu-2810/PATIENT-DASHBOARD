"""
Tests use an in-memory SQLite database created directly here, NOT
database.connection.get_engine() (which is wrapped in st.cache_resource
and reads st.secrets - neither of which behaves predictably outside a
real `streamlit run` process). Each test gets a fresh, isolated DB.
"""
from datetime import date, datetime, timedelta

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from auth.password import hash_password
from database.models import Base, LabResult, MedicalRecord, Patient, User, UserRole, Vital


@pytest.fixture()
def db_session():
    # StaticPool + check_same_thread=False: keeps the same in-memory DB
    # alive across the multiple connections SQLAlchemy opens during a
    # test, rather than each connection getting its own empty :memory: DB.
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()
        engine.dispose()


@pytest.fixture()
def make_user(db_session):
    def _make(email="user@test.dev", role=UserRole.DOCTOR, password="TestPass123!",
              is_active=True, patient_id=None):
        user = User(
            name="Test User", email=email, password_hash=hash_password(password),
            role=role, is_active=is_active, patient_id=patient_id,
        )
        db_session.add(user)
        db_session.commit()
        db_session.refresh(user)
        return user, password

    return _make


@pytest.fixture()
def make_patient(db_session):
    def _make(**overrides):
        defaults = dict(
            patient_identifier=overrides.pop("patient_identifier", f"PT-TEST-{id(overrides)}"),
            first_name="Jane", last_name="Doe", date_of_birth=date(1990, 5, 1),
            gender="Female", phone_number="555-0100", email="jane.doe@test.dev",
            emergency_contact_phone="555-0199", insurance_provider="Test Insurance",
            is_active=True,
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
            patient_id=patient.id, recorded_at=datetime.now() - timedelta(days=30),
            systolic_bp=118, diastolic_bp=76, heart_rate=72, respiratory_rate=16,
            temperature=98.6, oxygen_saturation=98, weight=150.0, height=66.0,
        )
        defaults.update(overrides)
        vital = Vital(**defaults)
        db_session.add(vital)
        db_session.commit()
        db_session.refresh(vital)
        return vital

    return _make


@pytest.fixture()
def make_diagnosis(db_session):
    def _make(patient, **overrides):
        defaults = dict(
            patient_id=patient.id, record_type="diagnosis", diagnosis_name="Hypertension",
            description="Chronic high blood pressure", status="Under Observation",
            recorded_date=date.today(), provider_name="Dr. Test",
        )
        defaults.update(overrides)
        record = MedicalRecord(**defaults)
        db_session.add(record)
        db_session.commit()
        db_session.refresh(record)
        return record

    return _make


@pytest.fixture()
def make_lab(db_session):
    def _make(patient, **overrides):
        defaults = dict(
            patient_id=patient.id, test_name="Blood Glucose (Fasting)", result_value=85.0,
            unit="mg/dL", reference_low=70.0, reference_high=100.0, recorded_date=date.today(),
        )
        defaults.update(overrides)
        lab = LabResult(**defaults)
        db_session.add(lab)
        db_session.commit()
        db_session.refresh(lab)
        return lab

    return _make
