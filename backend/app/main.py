from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.api import api_router
from app.config import settings
from app.database import SessionLocal, init_db
from app.ml.predictor import get_model
from app.seed import refresh_zone_predictions, seed_if_empty


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    db = SessionLocal()
    try:
        seed_if_empty(db)
        get_model()
        from app.models.entities import FloodZone

        pending = db.query(FloodZone).filter(FloodZone.flood_probability == 0).count()
        if pending:
            refresh_zone_predictions(db)
    finally:
        db.close()
    yield


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="AI-based hyperlocal flood prediction and evacuation decision-support prototype.",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list() + ["http://localhost:4173", "http://127.0.0.1:4173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(Exception)
async def unhandled_error(_: Request, exc: Exception) -> JSONResponse:
    if isinstance(exc, (HTTPException, StarletteHTTPException, RequestValidationError)):
        raise exc
    return JSONResponse(status_code=500, content={"detail": f"Internal server error: {exc}"})


app.include_router(api_router)


@app.get("/")
def root() -> dict:
    return {
        "name": settings.app_name,
        "version": settings.app_version,
        "disclaimer": (
            "AI FloodSafe is a decision-support prototype. Predictions are estimates "
            "and should not replace official emergency alerts or instructions from local authorities."
        ),
        "docs": "/docs",
    }
