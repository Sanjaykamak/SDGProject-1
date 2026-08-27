from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.entities import Alert, FloodPrediction, FloodZone, Location, Shelter
from app.services.evacuation import shelter_availability

router = APIRouter()


@router.get("/dashboard")
def dashboard(db: Session = Depends(get_db)) -> dict:
    zones = db.query(FloodZone).all()
    locations = db.query(Location).all()
    shelters = db.query(Shelter).all()
    alerts = (
        db.query(Alert)
        .filter(Alert.is_active.is_(True))
        .order_by(Alert.created_at.desc())
        .limit(12)
        .all()
    )
    predictions = db.query(FloodPrediction).order_by(FloodPrediction.timestamp.desc()).limit(20).all()

    high = [z for z in zones if z.risk_level == "HIGH"]
    extreme = [z for z in zones if z.risk_level == "EXTREME"]
    available = [s for s in shelters if shelter_availability(s) in {"YES", "LIMITED"}]
    affected = sum(z.population for z in zones if z.risk_level in {"HIGH", "EXTREME"})
    avg_prob = sum(z.flood_probability for z in zones) / len(zones) if zones else 0.0

    distribution = {"LOW": 0, "MODERATE": 0, "HIGH": 0, "EXTREME": 0}
    for zone in zones:
        distribution[zone.risk_level] = distribution.get(zone.risk_level, 0) + 1

    loc_map = {loc.id: loc.name for loc in locations}
    recommendations = []
    for pred in predictions:
        if pred.risk_level in {"HIGH", "EXTREME"}:
            recommendations.append(
                {
                    "location": loc_map.get(pred.location_id, "Unknown"),
                    "risk_level": pred.risk_level,
                    "probability": pred.probability,
                    "action": pred.recommended_action,
                }
            )
        if len(recommendations) >= 6:
            break

    return {
        "stats": {
            "monitored_areas": len(locations),
            "high_risk": len(high),
            "extreme_risk": len(extreme),
            "active_alerts": db.query(Alert).filter(Alert.is_active.is_(True)).count(),
            "available_shelters": len(available),
            "people_potentially_affected": affected,
            "average_flood_probability": round(avg_prob, 4),
        },
        "risk_distribution": [{"level": k, "count": v} for k, v in distribution.items()],
        "recent_alerts": [
            {
                "id": a.id,
                "type": a.alert_type,
                "title": a.title,
                "message": a.message,
                "probability": a.probability,
                "recommended_action": a.recommended_action,
                "created_at": a.created_at.isoformat(),
                "location": loc_map.get(a.location_id, None),
            }
            for a in alerts
        ],
        "recommendations": recommendations,
        "zones": [
            {
                "id": z.id,
                "name": z.name,
                "probability": z.flood_probability,
                "risk_level": z.risk_level,
                "population": z.population,
                "rainfall_mm": z.rainfall_mm,
                "river_level": z.river_level,
            }
            for z in sorted(zones, key=lambda item: item.flood_probability, reverse=True)
        ],
    }
