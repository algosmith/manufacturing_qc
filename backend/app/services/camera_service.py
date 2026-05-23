from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.camera import Camera
from app.schemas.camera import CameraCreate, CameraUpdate
from app.services.factory_service import ConflictError, NotFoundError, get_production_line


def list_cameras(db: Session, line_id: str) -> list[Camera]:
    get_production_line(db, line_id)
    statement = select(Camera).where(Camera.line_id == line_id).order_by(Camera.name)
    return list(db.scalars(statement))


def get_camera(db: Session, camera_id: str) -> Camera:
    camera = db.get(Camera, camera_id)
    if camera is None:
        raise NotFoundError("Camera not found")
    return camera


def create_camera(db: Session, line_id: str, payload: CameraCreate) -> Camera:
    get_production_line(db, line_id)
    camera = Camera(line_id=line_id, **payload.model_dump())
    db.add(camera)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise ConflictError("Camera name already exists for this production line") from exc
    db.refresh(camera)
    return camera


def update_camera(db: Session, camera_id: str, payload: CameraUpdate) -> Camera:
    camera = get_camera(db, camera_id)
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(camera, field, value)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise ConflictError("Camera name already exists for this production line") from exc
    db.refresh(camera)
    return camera


def delete_camera(db: Session, camera_id: str) -> None:
    camera = get_camera(db, camera_id)
    db.delete(camera)
    db.commit()


def set_camera_enabled(db: Session, camera_id: str, enabled: bool) -> Camera:
    camera = get_camera(db, camera_id)
    camera.enabled = enabled
    db.commit()
    db.refresh(camera)
    return camera
