from pydantic import BaseModel


class DashboardSummary(BaseModel):
    cameras_total: int
    cameras_online: int
    cameras_offline: int
    cameras_unknown: int
    defects_last_hour: int
    avg_quality_score: float | None
    unacknowledged_alerts: int


class CameraLiveSummary(BaseModel):
    camera_id: str
    camera_name: str
    status: str
    defects_last_hour: int
    avg_quality_score: float | None
    last_inspection_at: str | None
    stream_url: str | None
