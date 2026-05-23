from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.factory import Factory
from app.models.production_line import ProductionLine
from app.schemas.factory import (
    FactoryCreate,
    FactoryUpdate,
    ProductionLineCreate,
    ProductionLineUpdate,
)


class NotFoundError(ValueError):
    pass


class ConflictError(ValueError):
    pass


def list_factories(db: Session) -> list[Factory]:
    return list(db.scalars(select(Factory).order_by(Factory.name)))


def get_factory(db: Session, factory_id: str) -> Factory:
    factory = db.get(Factory, factory_id)
    if factory is None:
        raise NotFoundError("Factory not found")
    return factory


def create_factory(db: Session, payload: FactoryCreate) -> Factory:
    factory = Factory(**payload.model_dump())
    db.add(factory)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise ConflictError("Factory name already exists") from exc
    db.refresh(factory)
    return factory


def update_factory(db: Session, factory_id: str, payload: FactoryUpdate) -> Factory:
    factory = get_factory(db, factory_id)
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(factory, field, value)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise ConflictError("Factory name already exists") from exc
    db.refresh(factory)
    return factory


def list_production_lines(db: Session, factory_id: str) -> list[ProductionLine]:
    get_factory(db, factory_id)
    statement = (
        select(ProductionLine)
        .where(ProductionLine.factory_id == factory_id)
        .order_by(ProductionLine.name)
    )
    return list(db.scalars(statement))


def get_production_line(db: Session, line_id: str) -> ProductionLine:
    line = db.get(ProductionLine, line_id)
    if line is None:
        raise NotFoundError("Production line not found")
    return line


def create_production_line(
    db: Session,
    factory_id: str,
    payload: ProductionLineCreate,
) -> ProductionLine:
    get_factory(db, factory_id)
    line = ProductionLine(factory_id=factory_id, **payload.model_dump())
    db.add(line)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise ConflictError("Production line name already exists for this factory") from exc
    db.refresh(line)
    return line


def update_production_line(
    db: Session,
    line_id: str,
    payload: ProductionLineUpdate,
) -> ProductionLine:
    line = get_production_line(db, line_id)
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(line, field, value)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise ConflictError("Production line name already exists for this factory") from exc
    db.refresh(line)
    return line
