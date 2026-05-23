from datetime import datetime

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.errors import http_error_from_domain_error
from app.core.database import get_db
from app.schemas.inspection import (
    DefectSummary,
    InspectionCreate,
    InspectionRead,
    InspectionVLMUpdate,
)
from app.services import inspection_service

router = APIRouter(tags=["inspections"])


@router.post("/cameras/{camera_id}/inspections", response_model=InspectionRead, status_code=201)
def create_inspection(camera_id: str, payload: InspectionCreate, db: Session = Depends(get_db)):
    try:
        return inspection_service.create_inspection(db, camera_id, payload)
    except ValueError as exc:
        raise http_error_from_domain_error(exc) from exc


@router.get("/cameras/{camera_id}/inspections", response_model=list[InspectionRead])
def list_inspections(
    camera_id: str,
    limit: int = Query(default=50, ge=1, le=200),
    before: datetime | None = Query(default=None),
    db: Session = Depends(get_db),
):
    return inspection_service.list_inspections(db, camera_id, limit=limit, before=before)


@router.get("/inspections/{inspection_id}", response_model=InspectionRead)
def get_inspection(inspection_id: str, db: Session = Depends(get_db)):
    try:
        return inspection_service.get_inspection(db, inspection_id)
    except ValueError as exc:
        raise http_error_from_domain_error(exc) from exc


@router.patch("/inspections/{inspection_id}", response_model=InspectionRead)
def update_inspection_vlm(
    inspection_id: str, payload: InspectionVLMUpdate, db: Session = Depends(get_db)
):
    try:
        return inspection_service.apply_vlm_results(db, inspection_id, payload)
    except ValueError as exc:
        raise http_error_from_domain_error(exc) from exc


@router.get("/cameras/{camera_id}/defects/summary", response_model=DefectSummary)
def defect_summary(
    camera_id: str,
    window: int = Query(default=1, ge=1, le=24, description="Window in hours"),
    db: Session = Depends(get_db),
):
    return inspection_service.get_defect_summary(db, camera_id, window_hours=window)
