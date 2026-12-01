import re
from datetime import date

EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def validate_patient_form(
    first_name: str,
    last_name: str,
    date_of_birth,
    gender: str,
    email: str = "",
) -> list[str]:
    """Returns a list of user-friendly error messages; empty list means valid."""
    errors = []

    if not first_name or not first_name.strip():
        errors.append("First name is required.")
    if not last_name or not last_name.strip():
        errors.append("Last name is required.")
    if not gender:
        errors.append("Gender is required.")

    if date_of_birth is None:
        errors.append("Date of birth is required.")
    elif date_of_birth > date.today():
        errors.append("Date of birth cannot be in the future.")
    elif date_of_birth.year < 1900:
        errors.append("Date of birth is not valid.")

    if email and not EMAIL_PATTERN.match(email.strip()):
        errors.append("Email address is not valid.")

    return errors


def validate_vital_values(
    systolic_bp=None, diastolic_bp=None, heart_rate=None,
    respiratory_rate=None, temperature=None, oxygen_saturation=None,
) -> list[str]:
    errors = []
    checks = [
        (systolic_bp, 40, 300, "Systolic blood pressure"),
        (diastolic_bp, 20, 200, "Diastolic blood pressure"),
        (heart_rate, 20, 250, "Heart rate"),
        (respiratory_rate, 4, 60, "Respiratory rate"),
        (temperature, 90.0, 110.0, "Temperature"),
        (oxygen_saturation, 50, 100, "Oxygen saturation"),
    ]
    for value, low, high, label in checks:
        if value is not None and not (low <= value <= high):
            errors.append(f"{label} ({value}) is outside a plausible range ({low}-{high}).")
    return errors
