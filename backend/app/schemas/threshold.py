from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ThresholdCreate(BaseModel):
    defect_type: str | None = Field(default=None, max_length=64)
    max_defects_per_hour: int = Field(default=10, ge=1)
    yolo_confidence_threshold: float = Field(default=0.5, ge=0.0, le=1.0)
    severity_filter: str | None = Field(default=None, max_length=32)
    enabled: bool = True


class ThresholdUpdate(BaseModel):
    defect_type: str | None = Field(default=None, max_length=64)
    max_defects_per_hour: int | None = Field(default=None, ge=1)
    yolo_confidence_threshold: float | None = Field(default=None, ge=0.0, le=1.0)
    severity_filter: str | None = None
    enabled: bool | None = None


class ThresholdRead(BaseModel):
    id: str
    line_id: str
    defect_type: str | None
    max_defects_per_hour: int
    yolo_confidence_threshold: float
    severity_filter: str | None
    enabled: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
