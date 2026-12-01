"""
Generates synthetic/de-identified data for local development and demos.
No real patient data is used or represented anywhere in this script.

Run with: venv/bin/python seed.py
"""
import json
import random
from datetime import date, datetime, timedelta, timezone

from faker import Faker

from app.core.security import hash_password
from app.db.session import SessionLocal
from app.models.lab_result import LabResult
from app.models.medical_record import MedicalRecord
from app.models.patient import Patient
from app.models.user import User, UserRole
from app.models.vital import Vital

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

LAB_TESTS = [
    ("Complete Blood Count", "Normal", "", "4.5-11.0 x10^9/L", "completed"),
    ("Blood Glucose", "Elevated", "mg/dL", "70-100 mg/dL", "abnormal"),
    ("Cholesterol Panel", "Normal", "mg/dL", "<200 mg/dL", "completed"),
    ("Thyroid Panel (TSH)", "Normal", "mIU/L", "0.4-4.0 mIU/L", "completed"),
    ("Urinalysis", "Normal", "", "n/a", "completed"),
    ("Liver Function Panel", "Normal", "", "n/a", "completed"),
]


def random_dob():
    return fake.date_of_birth(minimum_age=18, maximum_age=90)


def seed_users(db):
    users = [
        {"name": "Dr. Jose Simmons", "email": "jose.simmons@techcare.dev", "role": UserRole.PROVIDER},
        {"name": "Admin User", "email": "admin@techcare.dev", "role": UserRole.ADMIN},
        {"name": "Front Desk Staff", "email": "staff@techcare.dev", "role": UserRole.STAFF},
    ]
    created = []
    for u in users:
        user = User(
            name=u["name"],
            email=u["email"],
            password_hash=hash_password("DemoPassword123!"),
            role=u["role"],
            is_active=True,
        )
        db.add(user)
        created.append(user)
    db.commit()
    for user in created:
        db.refresh(user)
    print(f"Seeded {len(created)} users. Demo login password for all: DemoPassword123!")
    return created


def seed_patients(db, count=15):
    patients = []
    for i in range(count):
        gender = random.choice(["Female", "Male"])
        first = fake.first_name_female() if gender == "Female" else fake.first_name_male()
        last = fake.last_name()
        patient = Patient(
            patient_identifier=f"PT-{i + 1:05d}",
            first_name=first,
            last_name=last,
            date_of_birth=random_dob(),
            gender=gender,
            phone_number=fake.phone_number()[:50],
            emergency_contact_phone=fake.phone_number()[:50],
            insurance_provider=random.choice(
                ["Sunrise Health Assurance", "BlueWave Insurance", "Horizon Medical Group", "Pacific Care Plus"]
            ),
            profile_picture_url=f"https://i.pravatar.cc/150?img={(i % 70) + 1}",
            status="active",
        )
        db.add(patient)
        patients.append(patient)
    db.commit()
    for p in patients:
        db.refresh(p)
    print(f"Seeded {len(patients)} patients.")
    return patients


def seed_vitals(db, patients, months=6):
    count = 0
    now = datetime.now(timezone.utc)
    for patient in patients:
        base_systolic = random.randint(105, 150)
        base_diastolic = random.randint(65, 90)
        for m in range(months, 0, -1):
            recorded_at = now - timedelta(days=30 * m)
            vital = Vital(
                patient_id=patient.id,
                recorded_at=recorded_at,
                systolic_bp=base_systolic + random.randint(-10, 15),
                diastolic_bp=base_diastolic + random.randint(-8, 8),
                heart_rate=random.randint(60, 95),
                respiratory_rate=random.randint(14, 22),
                temperature=round(random.uniform(97.2, 99.4), 1),
                oxygen_saturation=random.randint(95, 100),
                weight=round(random.uniform(110, 220), 1),
                height=round(random.uniform(60, 74), 1),
            )
            db.add(vital)
            count += 1
    db.commit()
    print(f"Seeded {count} vital readings across {len(patients)} patients.")


def seed_medical_records(db, patients, providers):
    count = 0
    provider_ids = [p.id for p in providers if p.role == UserRole.PROVIDER] or [None]
    for patient in patients:
        for name, description, status in random.sample(DIAGNOSES, k=random.randint(1, 3)):
            record = MedicalRecord(
                patient_id=patient.id,
                provider_id=random.choice(provider_ids),
                record_type="diagnosis",
                content=json.dumps({"name": name, "description": description, "status": status}),
            )
            db.add(record)
            count += 1

        note = MedicalRecord(
            patient_id=patient.id,
            provider_id=random.choice(provider_ids),
            record_type="note",
            content=fake.sentence(nb_words=12),
        )
        db.add(note)
        count += 1
    db.commit()
    print(f"Seeded {count} medical records.")


def seed_lab_results(db, patients):
    count = 0
    for patient in patients:
        for test_name, result, unit, ref_range, status in random.sample(LAB_TESTS, k=random.randint(2, 5)):
            lab = LabResult(
                patient_id=patient.id,
                test_name=test_name,
                result=result,
                unit=unit,
                reference_range=ref_range,
                status=status,
                recorded_date=date.today() - timedelta(days=random.randint(1, 180)),
            )
            db.add(lab)
            count += 1
    db.commit()
    print(f"Seeded {count} lab results.")


def main():
    db = SessionLocal()
    try:
        existing_patients = db.query(Patient).count()
        if existing_patients > 0:
            print(f"Database already has {existing_patients} patients. Skipping seed to avoid duplicates.")
            print("Delete rows manually (or drop/recreate the DB) if you want to reseed.")
            return

        providers = seed_users(db)
        patients = seed_patients(db, count=15)
        seed_vitals(db, patients)
        seed_medical_records(db, patients, providers)
        seed_lab_results(db, patients)
        print("Seed complete.")
    finally:
        db.close()


if __name__ == "__main__":
    main()
