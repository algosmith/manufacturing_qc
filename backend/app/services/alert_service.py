from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.alert import Alert
from app.models.mixins import new_uuid
from app.schemas.alert import AlertCreate
from app.services.factory_service import NotFoundError


def list_alerts(
    db: Session,
    acknowledged: bool | None = None,
    limit: int = 50,
) -> list[Alert]:
    stmt = select(Alert).order_by(Alert.created_at.desc()).limit(limit)
    if acknowledged is not None:
        stmt = stmt.where(Alert.acknowledged == acknowledged)
    return list(db.scalars(stmt))


def create_alert(db: Session, payload: AlertCreate) -> Alert:
    alert = Alert(
        id=new_uuid(),
        camera_id=payload.camera_id,
        inspection_id=payload.inspection_id,
        alert_type=payload.alert_type,
        severity=payload.severity,
        message=payload.message,
        acknowledged=False,
        created_at=datetime.now(tz=timezone.utc),
    )
    db.add(alert)
    db.commit()
    db.refresh(alert)
    return alert


def acknowledge_alert(db: Session, alert_id: str) -> Alert:
    alert = db.get(Alert, alert_id)
    if alert is None:
        raise NotFoundError("Alert not found")
    alert.acknowledged = True
    alert.acknowledged_at = datetime.now(tz=timezone.utc)
    db.commit()
    db.refresh(alert)
    return alert


def count_unacknowledged(db: Session) -> int:
    return db.scalar(
        select(Alert).where(Alert.acknowledged == False).with_only_columns(  # noqa: E712
            Alert.id
        ).correlate_except(Alert)
    ) or 0


def unacknowledged_count(db: Session) -> int:
    from sqlalchemy import func
    return db.scalar(
        select(func.count(Alert.id)).where(Alert.acknowledged == False)  # noqa: E712
    ) or 0
