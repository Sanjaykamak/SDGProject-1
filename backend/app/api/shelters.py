from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.entities import Shelter
from app.services.evacuation import evacuation_service, shelter_availability

router = APIRouter()


def _serialize(shelter: Shelter, extra: dict | None = None) -> dict:
    payload = {
        "id": shelter.id,
        "name": shelter.name,
        "latitude": shelter.latitude,
        "longitude": shelter.longitude,
        "capacity": shelter.capacity,
        "occupancy": shelter.occupancy,
        "remaining": max(0, shelter.capacity - shelter.occupancy),
        "available": shelter_availability(shelter),
        "safety_status": shelter.safety_status,
        "shelter_type": shelter.shelter_type,
        "contact": shelter.contact,
    }
    if extra:
        payload.update(extra)
    return payload


@router.get("/shelters")
def list_shelters(db: Session = Depends(get_db)) -> list[dict]:
    return [_serialize(s) for s in db.query(Shelter).order_by(Shelter.name).all()]


@router.get("/shelters/nearby")
def nearby_shelters(
    latitude: float = Query(..., ge=-90, le=90),
    longitude: float = Query(..., ge=-180, le=180),
    limit: int = Query(8, ge=1, le=50),
    db: Session = Depends(get_db),
) -> list[dict]:
    return evacuation_service.nearby_shelters(db, latitude, longitude, limit=limit)


@router.get("/shelters/{shelter_id}")
def get_shelter(shelter_id: int, db: Session = Depends(get_db)) -> dict:
    shelter = db.get(Shelter, shelter_id)
    if shelter is None:
        raise HTTPException(status_code=404, detail="Shelter not found")
    return _serialize(shelter)
