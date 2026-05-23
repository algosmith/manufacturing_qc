from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class DefectCreate(BaseModel):
    defect_type: str = Field(min_length=1, max_length=64)
    yolo_confidence: float = Field(ge=0.0, le=1.0)
    bbox_x: float | None = None
    bbox_y: float | None = None
    bbox_w: float | None = None
    bbox_h: float | None = None


class DefectVLMUpdate(BaseModel):
    vlm_confirmed: bool
    vlm_severity: str | None = Field(default=None, max_length=32)
    vlm_description: str | None = None


class DefectRead(BaseModel):
    id: str
    inspection_id: str
    defect_type: str
    yolo_confidence: float
    bbox_x: float | None
    bbox_y: float | None
    bbox_w: float | None
    bbox_h: float | None
    vlm_confirmed: bool | None
    vlm_severity: str | None
    vlm_description: str | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class InspectionCreate(BaseModel):
    captured_at: datetime
    frame_s3_key: str | None = None
    yolo_confidence_max: float | None = Field(default=None, ge=0.0, le=1.0)
    defects: list[DefectCreate] = []


class InspectionVLMUpdate(BaseModel):
    quality_score: float | None = Field(default=None, ge=0.0, le=100.0)
    passed: bool | None = None
    defect_updates: dict[str, DefectVLMUpdate] = {}


class InspectionRead(BaseModel):
    id: str
    camera_id: str
    captured_at: datetime
    frame_s3_key: str | None
    stage: str
    yolo_flagged: bool
    yolo_confidence_max: float | None
    quality_score: float | None
    defect_count: int
    passed: bool | None
    created_at: datetime
    defects: list[DefectRead] = []

    model_config = ConfigDict(from_attributes=True)


class DefectSummaryItem(BaseModel):
    defect_type: str
    severity: str | None
    count: int


class DefectSummary(BaseModel):
    camera_id: str
    window_hours: int
    total_defects: int
    by_type: list[DefectSummaryItem]
