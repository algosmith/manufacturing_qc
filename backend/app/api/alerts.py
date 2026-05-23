from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.errors import http_error_from_domain_error
from app.core.database import get_db
from app.schemas.alert import AlertCreate, AlertRead
from app.services import alert_service

router = APIRouter(prefix="/alerts", tags=["alerts"])


@router.get("", response_model=list[AlertRead])
def list_alerts(
    acknowledged: bool | None = Query(default=None),
    limit: int = Query(default=50, ge=1, le=200),
    db: Session = Depends(get_db),
):
    return alert_service.list_alerts(db, acknowledged=acknowledged, limit=limit)


@router.post("", response_model=AlertRead, status_code=201)
def create_alert(payload: AlertCreate, db: Session = Depends(get_db)):
    return alert_service.create_alert(db, payload)


@router.post("/{alert_id}/acknowledge", response_model=AlertRead)
def acknowledge_alert(alert_id: str, db: Session = Depends(get_db)):
    try:
        return alert_service.acknowledge_alert(db, alert_id)
    except ValueError as exc:
        raise http_error_from_domain_error(exc) from exc
