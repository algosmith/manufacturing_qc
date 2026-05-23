from datetime import datetime, timedelta, timezone

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.alert import Alert
from app.models.camera import Camera, CameraStatus
from app.models.defect import Defect
from app.models.inspection_result import InspectionResult
from app.schemas.dashboard import DashboardSummary


def get_summary(db: Session) -> DashboardSummary:
    cutoff = datetime.now(tz=timezone.utc) - timedelta(hours=1)

    cameras_total = db.scalar(select(func.count(Camera.id))) or 0
    cameras_online = db.scalar(
        select(func.count(Camera.id)).where(Camera.status == CameraStatus.online)
    ) or 0
    cameras_offline = db.scalar(
        select(func.count(Camera.id)).where(Camera.status == CameraStatus.offline)
    ) or 0
    cameras_unknown = cameras_total - cameras_online - cameras_offline

    recent_inspection_ids = db.scalars(
        select(InspectionResult.id).where(InspectionResult.captured_at >= cutoff)
    ).all()

    defects_last_hour = 0
    avg_quality: float | None = None

    if recent_inspection_ids:
        defects_last_hour = db.scalar(
            select(func.count(Defect.id))
            .where(Defect.inspection_id.in_(recent_inspection_ids))
            .where(Defect.vlm_confirmed.is_(True))
        ) or 0

        avg_quality = db.scalar(
            select(func.avg(InspectionResult.quality_score))
            .where(InspectionResult.id.in_(recent_inspection_ids))
            .where(InspectionResult.quality_score.is_not(None))
        )

    unacknowledged_alerts = db.scalar(
        select(func.count(Alert.id)).where(Alert.acknowledged == False)  # noqa: E712
    ) or 0

    return DashboardSummary(
        cameras_total=cameras_total,
        cameras_online=cameras_online,
        cameras_offline=cameras_offline,
        cameras_unknown=cameras_unknown,
        defects_last_hour=defects_last_hour,
        avg_quality_score=round(avg_quality, 1) if avg_quality is not None else None,
        unacknowledged_alerts=unacknowledged_alerts,
    )
