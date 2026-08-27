from __future__ import annotations

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.entities import EnvironmentalReading, HistoricalFlood, Location

router = APIRouter()


@router.get("/flood/history")
def flood_history(location_id: int | None = None, db: Session = Depends(get_db)) -> dict:
    loc_query = db.query(Location)
    if location_id is not None:
        loc_query = loc_query.filter(Location.id == location_id)
    locations = loc_query.all()
    loc_map = {loc.id: loc.name for loc in locations}

    events_q = db.query(HistoricalFlood).order_by(HistoricalFlood.event_date.desc())
    readings_q = db.query(EnvironmentalReading).order_by(EnvironmentalReading.timestamp.asc())
    if location_id is not None:
        events_q = events_q.filter(HistoricalFlood.location_id == location_id)
        readings_q = readings_q.filter(EnvironmentalReading.location_id == location_id)

    events = events_q.all()
    readings = readings_q.all()

    rainfall_trend = []
    river_trend = []
    by_day: dict[str, dict] = {}
    for reading in readings:
        day = reading.timestamp.date().isoformat()
        bucket = by_day.setdefault(day, {"rainfall": [], "river": []})
        bucket["rainfall"].append(reading.rainfall_mm)
        bucket["river"].append(reading.river_level)
    for day, bucket in sorted(by_day.items()):
        rainfall_trend.append(
            {"date": day, "rainfall_mm": round(sum(bucket["rainfall"]) / len(bucket["rainfall"]), 1)}
        )
        river_trend.append(
            {"date": day, "river_level": round(sum(bucket["river"]) / len(bucket["river"]), 2)}
        )

    frequency = {}
    for event in events:
        name = loc_map.get(event.location_id, "Unknown")
        frequency[name] = frequency.get(name, 0) + 1

    severity_counts = {"LOW": 0, "MODERATE": 0, "HIGH": 0, "EXTREME": 0}
    for event in events:
        severity_counts[event.severity] = severity_counts.get(event.severity, 0) + 1

    return {
        "rainfall_trend": rainfall_trend,
        "river_trend": river_trend,
        "flood_frequency": [{"location": k, "events": v} for k, v in sorted(frequency.items(), key=lambda x: -x[1])],
        "severity_counts": [{"severity": k, "count": v} for k, v in severity_counts.items()],
        "events": [
            {
                "id": event.id,
                "location": loc_map.get(event.location_id)
                or (db.get(Location, event.location_id).name if db.get(Location, event.location_id) else "Unknown"),
                "event_date": event.event_date.date().isoformat(),
                "rainfall_mm": event.rainfall_mm,
                "river_level": event.river_level,
                "severity": event.severity,
                "affected_population": event.affected_population,
                "duration_hours": event.duration_hours,
                "description": event.description,
            }
            for event in events
        ],
    }


@router.get("/history/locations")
def history_locations(q: str = Query(""), db: Session = Depends(get_db)) -> list[dict]:
    query = db.query(Location)
    if q:
        query = query.filter(Location.name.ilike(f"%{q}%"))
    return [{"id": loc.id, "name": loc.name} for loc in query.order_by(Location.name).all()]
