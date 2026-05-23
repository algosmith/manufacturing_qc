from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.orm import Session

from app.api.errors import http_error_from_domain_error
from app.core.database import get_db
from app.schemas.threshold import ThresholdCreate, ThresholdRead, ThresholdUpdate
from app.services import threshold_service

line_router = APIRouter(prefix="/lines", tags=["thresholds"])
threshold_router = APIRouter(prefix="/thresholds", tags=["thresholds"])


@line_router.get("/{line_id}/thresholds", response_model=list[ThresholdRead])
def list_thresholds(line_id: str, db: Session = Depends(get_db)):
    try:
        return threshold_service.list_thresholds(db, line_id)
    except ValueError as exc:
        raise http_error_from_domain_error(exc) from exc


@line_router.post("/{line_id}/thresholds", response_model=ThresholdRead, status_code=201)
def create_threshold(line_id: str, payload: ThresholdCreate, db: Session = Depends(get_db)):
    try:
        return threshold_service.create_threshold(db, line_id, payload)
    except ValueError as exc:
        raise http_error_from_domain_error(exc) from exc


@threshold_router.patch("/{threshold_id}", response_model=ThresholdRead)
def update_threshold(threshold_id: str, payload: ThresholdUpdate, db: Session = Depends(get_db)):
    try:
        return threshold_service.update_threshold(db, threshold_id, payload)
    except ValueError as exc:
        raise http_error_from_domain_error(exc) from exc


@threshold_router.delete("/{threshold_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_threshold(threshold_id: str, db: Session = Depends(get_db)):
    try:
        threshold_service.delete_threshold(db, threshold_id)
    except ValueError as exc:
        raise http_error_from_domain_error(exc) from exc
    return Response(status_code=status.HTTP_204_NO_CONTENT)
