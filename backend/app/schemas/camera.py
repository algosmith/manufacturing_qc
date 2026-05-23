from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, computed_field

from app.models.camera import CameraStatus


class CameraCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    location_label: str | None = Field(default=None, max_length=255)
    rtsp_url: str = Field(min_length=1, max_length=1024)
    enabled: bool = True
    sampling_interval_seconds: int = Field(default=5, ge=1)


class CameraUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=120)
    location_label: str | None = Field(default=None, max_length=255)
    rtsp_url: str | None = Field(default=None, min_length=1, max_length=1024)
    enabled: bool | None = None
    sampling_interval_seconds: int | None = Field(default=None, ge=1)
    status: CameraStatus | None = None


class CameraRead(BaseModel):
    id: str
    line_id: str
    name: str
    location_label: str | None
    rtsp_url: str = Field(exclude=True)
    enabled: bool
    sampling_interval_seconds: int
    status: CameraStatus
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)

    @computed_field
    @property
    def has_rtsp_url(self) -> bool:
        return bool(self.rtsp_url)
