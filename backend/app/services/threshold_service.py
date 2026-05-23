from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.quality_threshold import QualityThreshold
from app.models.mixins import new_uuid
from app.schemas.threshold import ThresholdCreate, ThresholdUpdate
from app.services.factory_service import NotFoundError, get_production_line
from datetime import datetime, timezone


def list_thresholds(db: Session, line_id: str) -> list[QualityThreshold]:
    get_production_line(db, line_id)
    return list(db.scalars(select(QualityThreshold).where(QualityThreshold.line_id == line_id)))


def create_threshold(db: Session, line_id: str, payload: ThresholdCreate) -> QualityThreshold:
    get_production_line(db, line_id)
    now = datetime.now(tz=timezone.utc)
    threshold = QualityThreshold(
        id=new_uuid(),
        line_id=line_id,
        created_at=now,
        updated_at=now,
        **payload.model_dump(),
    )
    db.add(threshold)
    db.commit()
    db.refresh(threshold)
    return threshold


def update_threshold(db: Session, threshold_id: str, payload: ThresholdUpdate) -> QualityThreshold:
    threshold = db.get(QualityThreshold, threshold_id)
    if threshold is None:
        raise NotFoundError("Threshold not found")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(threshold, field, value)
    threshold.updated_at = datetime.now(tz=timezone.utc)
    db.commit()
    db.refresh(threshold)
    return threshold


def delete_threshold(db: Session, threshold_id: str) -> None:
    threshold = db.get(QualityThreshold, threshold_id)
    if threshold is None:
        raise NotFoundError("Threshold not found")
    db.delete(threshold)
    db.commit()
