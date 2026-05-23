from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.errors import http_error_from_domain_error
from app.core.database import get_db
from app.schemas.factory import (
    FactoryCreate,
    FactoryRead,
    FactoryUpdate,
    ProductionLineCreate,
    ProductionLineRead,
)
from app.services import factory_service

router = APIRouter(prefix="/factories", tags=["factories"])


@router.post("", response_model=FactoryRead, status_code=201)
def create_factory(payload: FactoryCreate, db: Session = Depends(get_db)):
    try:
        return factory_service.create_factory(db, payload)
    except ValueError as exc:
        raise http_error_from_domain_error(exc) from exc


@router.get("", response_model=list[FactoryRead])
def list_factories(db: Session = Depends(get_db)):
    return factory_service.list_factories(db)


@router.get("/{factory_id}", response_model=FactoryRead)
def get_factory(factory_id: str, db: Session = Depends(get_db)):
    try:
        return factory_service.get_factory(db, factory_id)
    except ValueError as exc:
        raise http_error_from_domain_error(exc) from exc


@router.patch("/{factory_id}", response_model=FactoryRead)
def update_factory(
    factory_id: str,
    payload: FactoryUpdate,
    db: Session = Depends(get_db),
):
    try:
        return factory_service.update_factory(db, factory_id, payload)
    except ValueError as exc:
        raise http_error_from_domain_error(exc) from exc


@router.post("/{factory_id}/lines", response_model=ProductionLineRead, status_code=201)
def create_production_line(
    factory_id: str,
    payload: ProductionLineCreate,
    db: Session = Depends(get_db),
):
    try:
        return factory_service.create_production_line(db, factory_id, payload)
    except ValueError as exc:
        raise http_error_from_domain_error(exc) from exc


@router.get("/{factory_id}/lines", response_model=list[ProductionLineRead])
def list_production_lines(factory_id: str, db: Session = Depends(get_db)):
    try:
        return factory_service.list_production_lines(db, factory_id)
    except ValueError as exc:
        raise http_error_from_domain_error(exc) from exc
