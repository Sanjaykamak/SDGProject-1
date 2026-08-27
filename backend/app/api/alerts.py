from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.entities import Alert, Location

router = APIRouter()


class AlertCreate(BaseModel):
    location_id: int | None = None
    alert_type: str = Field(..., min_length=3, max_length=40)
    title: str = Field(..., min_length=3, max_length=200)
    message: str = Field(..., min_length=3)
    probability: float = Field(0.0, ge=0, le=1)
    recommended_action: str = ""


@router.get("/alerts")
def list_alerts(
    active_only: bool = Query(True),
    db: Session = Depends(get_db),
) -> list[dict]:
    query = db.query(Alert).order_by(Alert.created_at.desc())
    if active_only:
        query = query.filter(Alert.is_active.is_(True))
    loc_map = {loc.id: loc.name for loc in db.query(Location).all()}
    return [
        {
            "id": alert.id,
            "location_id": alert.location_id,
            "location": loc_map.get(alert.location_id),
            "alert_type": alert.alert_type,
            "title": alert.title,
            "message": alert.message,
            "probability": alert.probability,
            "recommended_action": alert.recommended_action,
            "created_at": alert.created_at.isoformat(),
            "is_active": alert.is_active,
        }
        for alert in query.all()
    ]


@router.post("/alerts")
def create_alert(payload: AlertCreate, db: Session = Depends(get_db)) -> dict:
    allowed = {"INFO", "WARNING", "HIGH RISK", "EXTREME RISK"}
    alert_type = payload.alert_type.upper()
    if alert_type not in allowed:
        raise HTTPException(status_code=422, detail=f"alert_type must be one of {sorted(allowed)}")
    if payload.location_id is not None and db.get(Location, payload.location_id) is None:
        raise HTTPException(status_code=404, detail="Location not found")
    alert = Alert(
        location_id=payload.location_id,
        alert_type=alert_type,
        title=payload.title,
        message=payload.message,
        probability=payload.probability,
        recommended_action=payload.recommended_action,
        is_active=True,
    )
    db.add(alert)
    db.commit()
    db.refresh(alert)
    return {"id": alert.id, "status": "created"}


@router.post("/alerts/{alert_id}/ack")
def acknowledge_alert(alert_id: int, db: Session = Depends(get_db)) -> dict:
    alert = db.get(Alert, alert_id)
    if alert is None:
        raise HTTPException(status_code=404, detail="Alert not found")
    alert.is_active = False
    db.commit()
    return {"id": alert.id, "is_active": False}
