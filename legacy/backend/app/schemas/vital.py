from datetime import datetime
from typing import Optional

from pydantic import BaseModel, computed_field, ConfigDict

from app.core import clinical_ranges as ranges


class VitalCreate(BaseModel):
    recorded_at: datetime
    systolic_bp: Optional[int] = None
    diastolic_bp: Optional[int] = None
    heart_rate: Optional[int] = None
    respiratory_rate: Optional[int] = None
    temperature: Optional[float] = None
    oxygen_saturation: Optional[int] = None
    weight: Optional[float] = None
    height: Optional[float] = None


class VitalOut(BaseModel):
    id: int
    recorded_at: datetime
    systolic_bp: Optional[int] = None
    diastolic_bp: Optional[int] = None
    heart_rate: Optional[int] = None
    respiratory_rate: Optional[int] = None
    temperature: Optional[float] = None
    oxygen_saturation: Optional[int] = None
    weight: Optional[float] = None
    height: Optional[float] = None

    @computed_field
    @property
    def systolic_level(self) -> Optional[str]:
        return ranges.systolic_level(self.systolic_bp)

    @computed_field
    @property
    def diastolic_level(self) -> Optional[str]:
        return ranges.diastolic_level(self.diastolic_bp)

    @computed_field
    @property
    def heart_rate_level(self) -> Optional[str]:
        return ranges.heart_rate_level(self.heart_rate)

    @computed_field
    @property
    def respiratory_rate_level(self) -> Optional[str]:
        return ranges.respiratory_rate_level(self.respiratory_rate)

    @computed_field
    @property
    def temperature_level(self) -> Optional[str]:
        return ranges.temperature_level(self.temperature)

    model_config = ConfigDict(from_attributes=True)
