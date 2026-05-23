from fastapi import APIRouter

from app.api.alerts import router as alerts_router
from app.api.cameras import camera_router, line_router as camera_line_router
from app.api.dashboard import router as dashboard_router
from app.api.factories import router as factories_router
from app.api.health import router as health_router
from app.api.inspections import router as inspections_router
from app.api.thresholds import line_router as threshold_line_router, threshold_router

api_router = APIRouter()
api_router.include_router(health_router)
api_router.include_router(factories_router)
api_router.include_router(camera_line_router)
api_router.include_router(camera_router)
api_router.include_router(threshold_line_router)
api_router.include_router(threshold_router)
api_router.include_router(inspections_router)
api_router.include_router(alerts_router)
api_router.include_router(dashboard_router)
