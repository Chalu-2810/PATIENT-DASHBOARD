import json
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, computed_field, ConfigDict


class MedicalRecordCreate(BaseModel):
    provider_id: Optional[int] = None
    record_type: str
    content: str


class DiagnosisDetail(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None


class MedicalRecordOut(BaseModel):
    id: int
    provider_id: Optional[int] = None
    record_type: str
    content: str
    created_at: datetime
    updated_at: datetime

    @computed_field
    @property
    def diagnosis(self) -> Optional[DiagnosisDetail]:
        """For record_type == 'diagnosis', `content` is stored as a JSON
        string ({name, description, status}) - see the comment in
        app/models/medical_record.py for why. Parsed back out here so API
        consumers don't need to know about that storage detail. Falls back
        to None (not an error) if content isn't valid JSON, since other
        record types legitimately store plain free text in `content`."""
        if self.record_type != "diagnosis":
            return None
        try:
            data = json.loads(self.content)
            return DiagnosisDetail(**data)
        except (json.JSONDecodeError, TypeError):
            return None

    model_config = ConfigDict(from_attributes=True)
