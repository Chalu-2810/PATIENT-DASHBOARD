"""
Synthetic demo data generator. Deterministic (fixed Faker/random seed) so
the app behaves consistently across restarts and for anyone who clones it.
No real patient data anywhere in this file or its output.
"""
import json
import random
from datetime import date, datetime, timedelta

from faker import Faker
from sqlalchemy.orm import Session

from auth.password import hash_password
from database.models import LabResult, MedicalRecord, Patient, User, UserRole, Vital

fake = Faker()
Faker.seed(42)
random.seed(42)

DIAGNOSES = [
    ("Hypertension", "Chronic high blood pressure", "Under Observation"),
    ("Type 2 Diabetes", "Insulin resistance and elevated blood sugar", "Managed"),
    ("Asthma", "Recurrent episodes of bronchial constriction", "Stable"),
    ("Hypothyroidism", "Underactive thyroid gland", "Managed"),
    ("Seasonal Allergies", "IgE-mediated response to environmental allergens", "Resolved"),
    ("Anemia", "Lower than normal red blood cell count", "Under Observation"),
]

# (test_name, unit, reference_low, reference_high, typical_value_range)
LAB_TESTS = [
    ("Hemoglobin", "g/dL", 12.0, 17.5, (10.0, 18.5)),
    ("Blood Glucose (Fasting)", "mg/dL", 70, 100, (65, 160)),
    ("Total Cholesterol", "mg/dL", 0, 200, (140, 260)),
    ("TSH", "mIU/L", 0.4, 4.0, (0.2, 6.0)),
    ("White Blood Cell Count", "x10^9/L", 4.5, 11.0, (3.5, 13.0)),
    ("Creatinine", "mg/dL", 0.6, 1.3, (0.4, 1.8)),
]


def database_has_data(db: Session) -> bool:
    return db.query(Patient).count() > 0


def seed_users(db: Session, patients: list[Patient]):
    users = [
        User(
            name="Dr. Jose Simmons",
            email="demo@patientdashboard.app",
            password_hash=hash_password("DemoPassword123!"),
            role=UserRole.DOCTOR,
            is_active=True,
        ),
        User(
            name="Admin User",
            email="admin@patientdashboard.app",
            password_hash=hash_password("DemoPassword123!"),
            role=UserRole.ADMIN,
            is_active=True,
        ),
    ]
    db.add_all(users)
    db.flush()

    # One PATIENT-role demo login, linked to an actual patient record so
    # patient-isolation ("can only see their own data") is demonstrable,
    # not just a role label with no real enforcement path.
    if patients:
        linked_patient = patients[0]
        patient_user = User(
            name=f"{linked_patient.first_name} {linked_patient.last_name}",
            email="patient@patientdashboard.app",
            password_hash=hash_password("DemoPassword123!"),
            role=UserRole.PATIENT,
            is_active=True,
            patient_id=linked_patient.id,
        )
        db.add(patient_user)

    db.commit()


def seed_patients(db: Session, count: int = 18) -> list[Patient]:
    patients = []
    for i in range(count):
        gender = random.choice(["Female", "Male"])
        first = fake.first_name_female() if gender == "Female" else fake.first_name_male()
        patient = Patient(
            patient_identifier=f"PT-{i + 1:05d}",
            first_name=first,
            last_name=fake.last_name(),
            date_of_birth=fake.date_of_birth(minimum_age=18, maximum_age=90),
            gender=gender,
            phone_number=fake.phone_number()[:50],
            email=fake.unique.email(),
            emergency_contact_phone=fake.phone_number()[:50],
            insurance_provider=random.choice(
                ["Sunrise Health Assurance", "BlueWave Insurance", "Horizon Medical Group", "Pacific Care Plus"]
            ),
            profile_picture_url=f"https://i.pravatar.cc/150?img={(i % 70) + 1}",
            is_active=True,
        )
        db.add(patient)
        patients.append(patient)
    db.commit()
    for p in patients:
        db.refresh(p)
    return patients


def seed_vitals(db: Session, patients: list[Patient], months: int = 6):
    now = datetime.now()
    for patient in patients:
        base_systolic = random.randint(105, 150)
        base_diastolic = random.randint(65, 90)
        for m in range(months, 0, -1):
            db.add(
                Vital(
                    patient_id=patient.id,
                    recorded_at=now - timedelta(days=30 * m),
                    systolic_bp=base_systolic + random.randint(-10, 15),
                    diastolic_bp=base_diastolic + random.randint(-8, 8),
                    heart_rate=random.randint(60, 95),
                    respiratory_rate=random.randint(14, 22),
                    temperature=round(random.uniform(97.2, 99.4), 1),
                    oxygen_saturation=random.randint(95, 100),
                    weight=round(random.uniform(110, 220), 1),
                    height=round(random.uniform(60, 74), 1),
                )
            )
    db.commit()


def seed_medical_records(db: Session, patients: list[Patient]):
    for patient in patients:
        for name, description, status in random.sample(DIAGNOSES, k=random.randint(1, 3)):
            db.add(
                MedicalRecord(
                    patient_id=patient.id,
                    provider_name="Dr. Jose Simmons",
                    record_type="diagnosis",
                    diagnosis_name=name,
                    description=description,
                    status=status,
                    recorded_date=date.today() - timedelta(days=random.randint(10, 400)),
                )
            )
    db.commit()


def seed_lab_results(db: Session, patients: list[Patient]):
    for patient in patients:
        for test_name, unit, low, high, value_range in random.sample(LAB_TESTS, k=random.randint(2, 5)):
            value = round(random.uniform(*value_range), 2)
            db.add(
                LabResult(
                    patient_id=patient.id,
                    test_name=test_name,
                    result_value=value,
                    unit=unit,
                    reference_low=low,
                    reference_high=high,
                    recorded_date=date.today() - timedelta(days=random.randint(1, 180)),
                )
            )
    db.commit()


def seed_database(db: Session, force: bool = False):
    """Idempotent: does nothing if patients already exist, unless force=True."""
    if database_has_data(db) and not force:
        return False

    if force:
        db.query(LabResult).delete()
        db.query(MedicalRecord).delete()
        db.query(User).filter(User.patient_id.isnot(None)).delete(synchronize_session=False)
        db.query(Vital).delete()
        db.query(Patient).delete()
        db.query(User).delete()
        db.commit()

    patients = seed_patients(db)
    seed_vitals(db, patients)
    seed_medical_records(db, patients)
    seed_lab_results(db, patients)
    seed_users(db, patients)
    return True
