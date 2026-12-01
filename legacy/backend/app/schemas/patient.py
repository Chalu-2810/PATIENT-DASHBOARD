from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel, computed_field, ConfigDict


def _calculate_age(dob: date) -> int:
    today = date.today()
    return today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))


class PatientBase(BaseModel):
    first_name: str
    last_name: str
    date_of_birth: date
    gender: str
    phone_number: Optional[str] = None
    emergency_contact_phone: Optional[str] = None
    insurance_provider: Optional[str] = None
    profile_picture_url: Optional[str] = None


class PatientCreate(PatientBase):
    patient_identifier: Optional[str] = None  # auto-generated if omitted


class PatientUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    date_of_birth: Optional[date] = None
    gender: Optional[str] = None
    phone_number: Optional[str] = None
    emergency_contact_phone: Optional[str] = None
    insurance_provider: Optional[str] = None
    profile_picture_url: Optional[str] = None
    status: Optional[str] = None


class PatientSummary(BaseModel):
    """Lightweight shape for the sidebar list - avoids pulling every
    patient's full vitals/labs/records history just to render a list."""

    id: int
    patient_identifier: str
    first_name: str
    last_name: str
    gender: str
    date_of_birth: date
    profile_picture_url: Optional[str] = None
    status: str

    @computed_field
    @property
    def age(self) -> int:
        return _calculate_age(self.date_of_birth)

    model_config = ConfigDict(from_attributes=True)


class PatientDetail(PatientSummary):
    phone_number: Optional[str] = None
    emergency_contact_phone: Optional[str] = None
    insurance_provider: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
