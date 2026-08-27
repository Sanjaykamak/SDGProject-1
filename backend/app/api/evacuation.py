from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.entities import Location, Road
from app.schemas.flood import EvacuationRequest
from app.services.evacuation import evacuation_service

router = APIRouter()


@router.post("/evacuation/recommend")
def recommend_evacuation(payload: EvacuationRequest, db: Session = Depends(get_db)) -> dict:
    lat = payload.latitude
    lon = payload.longitude
    if payload.location_id is not None:
        location = db.get(Location, payload.location_id)
        if location is None:
            raise HTTPException(status_code=404, detail="Location not found")
        lat = location.latitude
        lon = location.longitude
    if lat is None or lon is None:
        raise HTTPException(status_code=422, detail="Provide location_id or latitude/longitude")
    return evacuation_service.recommend(db, lat, lon, people_count=payload.people_count)


@router.get("/roads")
def list_roads(db: Session = Depends(get_db)) -> list[dict]:
    roads = db.query(Road).all()
    return [
        {
            "id": road.id,
            "name": road.name,
            "from": [road.from_lat, road.from_lon],
            "to": [road.to_lat, road.to_lon],
            "length_km": road.length_km,
            "is_flooded": road.is_flooded,
            "risk_level": road.risk_level,
            "accessible": road.accessible,
        }
        for road in roads
    ]
