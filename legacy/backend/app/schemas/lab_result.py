from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict


class LabResultCreate(BaseModel):
    test_name: str
    result: str
    unit: Optional[str] = None
    reference_range: Optional[str] = None
    status: str = "completed"
    recorded_date: date


class LabResultOut(BaseModel):
    id: int
    test_name: str
    result: str
    unit: Optional[str] = None
    reference_range: Optional[str] = None
    status: str
    recorded_date: date
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
