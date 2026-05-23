from datetime import datetime

from pydantic import BaseModel, ConfigDict


class AlertRead(BaseModel):
    id: str
    camera_id: str
    inspection_id: str | None
    alert_type: str
    severity: str
    message: str
    acknowledged: bool
    acknowledged_at: datetime | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class AlertCreate(BaseModel):
    camera_id: str
    inspection_id: str | None = None
    alert_type: str
    severity: str
    message: str
