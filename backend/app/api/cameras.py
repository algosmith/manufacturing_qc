from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.orm import Session

from app.api.errors import http_error_from_domain_error
from app.core.database import get_db
from app.schemas.camera import CameraCreate, CameraRead, CameraUpdate
from app.services import camera_service

line_router = APIRouter(prefix="/lines", tags=["cameras"])
camera_router = APIRouter(prefix="/cameras", tags=["cameras"])


@line_router.post("/{line_id}/cameras", response_model=CameraRead, status_code=201)
def create_camera(
    line_id: str,
    payload: CameraCreate,
    db: Session = Depends(get_db),
):
    try:
        return camera_service.create_camera(db, line_id, payload)
    except ValueError as exc:
        raise http_error_from_domain_error(exc) from exc


@line_router.get("/{line_id}/cameras", response_model=list[CameraRead])
def list_cameras(line_id: str, db: Session = Depends(get_db)):
    try:
        return camera_service.list_cameras(db, line_id)
    except ValueError as exc:
        raise http_error_from_domain_error(exc) from exc


@camera_router.get("/{camera_id}", response_model=CameraRead)
def get_camera(camera_id: str, db: Session = Depends(get_db)):
    try:
        return camera_service.get_camera(db, camera_id)
    except ValueError as exc:
        raise http_error_from_domain_error(exc) from exc


@camera_router.patch("/{camera_id}", response_model=CameraRead)
def update_camera(
    camera_id: str,
    payload: CameraUpdate,
    db: Session = Depends(get_db),
):
    try:
        return camera_service.update_camera(db, camera_id, payload)
    except ValueError as exc:
        raise http_error_from_domain_error(exc) from exc


@camera_router.delete("/{camera_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_camera(camera_id: str, db: Session = Depends(get_db)):
    try:
        camera_service.delete_camera(db, camera_id)
    except ValueError as exc:
        raise http_error_from_domain_error(exc) from exc
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@camera_router.post("/{camera_id}/enable", response_model=CameraRead)
def enable_camera(camera_id: str, db: Session = Depends(get_db)):
    try:
        return camera_service.set_camera_enabled(db, camera_id, True)
    except ValueError as exc:
        raise http_error_from_domain_error(exc) from exc


@camera_router.post("/{camera_id}/disable", response_model=CameraRead)
def disable_camera(camera_id: str, db: Session = Depends(get_db)):
    try:
        return camera_service.set_camera_enabled(db, camera_id, False)
    except ValueError as exc:
        raise http_error_from_domain_error(exc) from exc
