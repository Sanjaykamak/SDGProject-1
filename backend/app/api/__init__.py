from fastapi import APIRouter

from app.api import alerts, dashboard, data, demo, evacuation, flood, health, history, shelters

api_router = APIRouter()
api_router.include_router(health.router, prefix="/api", tags=["health"])
api_router.include_router(dashboard.router, prefix="/api", tags=["dashboard"])
api_router.include_router(flood.router, prefix="/api", tags=["flood"])
api_router.include_router(shelters.router, prefix="/api", tags=["shelters"])
api_router.include_router(evacuation.router, prefix="/api", tags=["evacuation"])
api_router.include_router(alerts.router, prefix="/api", tags=["alerts"])
api_router.include_router(history.router, prefix="/api", tags=["history"])
api_router.include_router(data.router, prefix="/api", tags=["data"])
api_router.include_router(demo.router, prefix="/api", tags=["demo"])
