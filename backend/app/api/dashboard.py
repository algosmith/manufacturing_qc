from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.database import get_db
from app.models.camera import Camera
from app.schemas.dashboard import CameraLiveSummary, DashboardSummary
from app.services import dashboard_service, inspection_service

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("/summary", response_model=DashboardSummary)
def get_summary(db: Session = Depends(get_db)):
    return dashboard_service.get_summary(db)


@router.get("/cameras", response_model=list[CameraLiveSummary])
def get_camera_live_summaries(db: Session = Depends(get_db)):
    settings = get_settings()
    cameras = db.query(Camera).all()
    result = []
    for cam in cameras:
        summary = inspection_service.get_defect_summary(db, cam.id, window_hours=1)
        inspections = inspection_service.list_inspections(db, cam.id, limit=1)
        last_at = inspections[0].captured_at.isoformat() if inspections else None
        avg_qs = None
        if inspections and inspections[0].quality_score is not None:
            avg_qs = inspections[0].quality_score

        stream_url = f"{settings.mediamtx_url}/{cam.id}" if cam.rtsp_url else None
        result.append(
            CameraLiveSummary(
                camera_id=cam.id,
                camera_name=cam.name,
                status=cam.status,
                defects_last_hour=summary.total_defects,
                avg_quality_score=avg_qs,
                last_inspection_at=last_at,
                stream_url=stream_url,
            )
        )
    return result


@router.get("/cameras/{camera_id}/stream-url")
def get_stream_url(camera_id: str, db: Session = Depends(get_db)):
    settings = get_settings()
    camera = db.get(Camera, camera_id)
    if camera is None or not camera.rtsp_url:
        return {"stream_url": None}
    return {"stream_url": f"{settings.mediamtx_url}/{camera_id}"}
