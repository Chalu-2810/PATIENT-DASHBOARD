from datetime import date

from sqlalchemy import Date, DateTime, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base_class import Base


class Patient(Base):
    __tablename__ = "patients"

    id: Mapped[int] = mapped_column(primary_key=True)
    patient_identifier: Mapped[str] = mapped_column(String(50), unique=True, index=True, nullable=False)
    first_name: Mapped[str] = mapped_column(String(100), nullable=False)
    last_name: Mapped[str] = mapped_column(String(100), nullable=False)
    date_of_birth: Mapped[date] = mapped_column(Date, nullable=False)
    gender: Mapped[str] = mapped_column(String(50), nullable=False)
    phone_number: Mapped[str] = mapped_column(String(50), nullable=True)
    emergency_contact_phone: Mapped[str] = mapped_column(String(50), nullable=True)
    insurance_provider: Mapped[str] = mapped_column(String(200), nullable=True)

    # Not in the original 5-field spec for this table - added because the
    # existing frontend renders an avatar in three places (sidebar, profile
    # card) and has no other source for one. Flagged here rather than
    # added silently.
    profile_picture_url: Mapped[str] = mapped_column(String(500), nullable=True)

    # Used for soft-delete per the DELETE endpoint's archive requirement,
    # instead of a hard row delete.
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="active")

    created_at: Mapped[object] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[object] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    vitals = relationship("Vital", back_populates="patient", cascade="all, delete-orphan")
    medical_records = relationship("MedicalRecord", back_populates="patient", cascade="all, delete-orphan")
    lab_results = relationship("LabResult", back_populates="patient", cascade="all, delete-orphan")
