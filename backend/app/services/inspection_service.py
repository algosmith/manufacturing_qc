from datetime import datetime, timezone

from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.models.defect import Defect
from app.models.inspection_result import InspectionResult, InspectionStage
from app.models.mixins import new_uuid
from app.schemas.inspection import (
    DefectSummary,
    DefectSummaryItem,
    InspectionCreate,
    InspectionVLMUpdate,
)
from app.services.factory_service import NotFoundError


def create_inspection(db: Session, camera_id: str, payload: InspectionCreate) -> InspectionResult:
    now = datetime.now(tz=timezone.utc)
    inspection = InspectionResult(
        id=new_uuid(),
        camera_id=camera_id,
        captured_at=payload.captured_at,
        frame_s3_key=payload.frame_s3_key,
        stage=InspectionStage.vlm_pending,
        yolo_flagged=True,
        yolo_confidence_max=payload.yolo_confidence_max,
        defect_count=len(payload.defects),
        created_at=now,
    )
    db.add(inspection)
    db.flush()

    for d in payload.defects:
        defect = Defect(
            id=new_uuid(),
            inspection_id=inspection.id,
            defect_type=d.defect_type,
            yolo_confidence=d.yolo_confidence,
            bbox_x=d.bbox_x,
            bbox_y=d.bbox_y,
            bbox_w=d.bbox_w,
            bbox_h=d.bbox_h,
            created_at=now,
        )
        db.add(defect)

    db.commit()
    db.refresh(inspection)
    return inspection


def apply_vlm_results(db: Session, inspection_id: str, payload: InspectionVLMUpdate) -> InspectionResult:
    inspection = db.get(InspectionResult, inspection_id)
    if inspection is None:
        raise NotFoundError("Inspection not found")

    inspection.quality_score = payload.quality_score
    inspection.passed = payload.passed
    inspection.stage = InspectionStage.vlm_complete

    for defect_id, update in payload.defect_updates.items():
        defect = db.get(Defect, defect_id)
        if defect and defect.inspection_id == inspection_id:
            defect.vlm_confirmed = update.vlm_confirmed
            defect.vlm_severity = update.vlm_severity
            defect.vlm_description = update.vlm_description

    confirmed_count = sum(
        1 for d in inspection.defects if d.vlm_confirmed is True
    )
    inspection.defect_count = confirmed_count

    db.commit()
    db.refresh(inspection)
    return inspection


def list_inspections(
    db: Session,
    camera_id: str,
    limit: int = 50,
    before: datetime | None = None,
) -> list[InspectionResult]:
    stmt = (
        select(InspectionResult)
        .where(InspectionResult.camera_id == camera_id)
        .options(selectinload(InspectionResult.defects))
        .order_by(InspectionResult.captured_at.desc())
        .limit(limit)
    )
    if before:
        stmt = stmt.where(InspectionResult.captured_at < before)
    return list(db.scalars(stmt))


def get_inspection(db: Session, inspection_id: str) -> InspectionResult:
    stmt = (
        select(InspectionResult)
        .where(InspectionResult.id == inspection_id)
        .options(selectinload(InspectionResult.defects))
    )
    result = db.scalar(stmt)
    if result is None:
        raise NotFoundError("Inspection not found")
    return result


def get_defect_summary(db: Session, camera_id: str, window_hours: int = 1) -> DefectSummary:
    from datetime import timedelta
    cutoff = datetime.now(tz=timezone.utc) - timedelta(hours=window_hours)

    inspection_ids = db.scalars(
        select(InspectionResult.id)
        .where(InspectionResult.camera_id == camera_id)
        .where(InspectionResult.captured_at >= cutoff)
    ).all()

    if not inspection_ids:
        return DefectSummary(camera_id=camera_id, window_hours=window_hours, total_defects=0, by_type=[])

    rows = db.execute(
        select(Defect.defect_type, Defect.vlm_severity, func.count(Defect.id).label("cnt"))
        .where(Defect.inspection_id.in_(inspection_ids))
        .where(Defect.vlm_confirmed.is_(True))
        .group_by(Defect.defect_type, Defect.vlm_severity)
    ).all()

    total = sum(r.cnt for r in rows)
    by_type = [DefectSummaryItem(defect_type=r.defect_type, severity=r.vlm_severity, count=r.cnt) for r in rows]
    return DefectSummary(camera_id=camera_id, window_hours=window_hours, total_defects=total, by_type=by_type)
