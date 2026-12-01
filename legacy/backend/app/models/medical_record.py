from sqlalchemy import DateTime, ForeignKey, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base_class import Base


class MedicalRecord(Base):
    __tablename__ = "medical_records"

    id: Mapped[int] = mapped_column(primary_key=True)
    patient_id: Mapped[int] = mapped_column(
        ForeignKey("patients.id", ondelete="CASCADE"), index=True, nullable=False
    )
    provider_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), index=True, nullable=True
    )

    # "diagnosis" | "note" | "procedure" etc. The existing frontend's
    # DiagnosticListTable expects structured {name, description, status}
    # rows, which doesn't fit a single free-text `content` column per the
    # given schema. Rather than add an undiscussed 6th table, record_type
    # "diagnosis" entries store `content` as a JSON string
    # ({"name", "description", "status"}), parsed back out in the API
    # response layer (see app/schemas/patient.py). Both the seed script
    # and the API own this contract, so it isn't fragile string-parsing
    # of arbitrary free text - only ever round-trips data this app wrote.
    record_type: Mapped[str] = mapped_column(String(50), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)

    created_at: Mapped[object] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[object] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    patient = relationship("Patient", back_populates="medical_records")
