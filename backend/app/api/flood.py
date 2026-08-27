from __future__ import annotations

import json

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.ml.predictor import get_model
from app.models.entities import EnvironmentalReading, FloodPrediction, FloodZone, Location
from app.schemas.flood import PredictRequest, PredictResponse
from app.services.river import river_service
from app.services.weather import weather_service

router = APIRouter()


def _location_payload(loc: Location) -> dict:
    latest = (
        loc.readings[-1]
        if loc.readings
        else None
    )
    return {
        "id": loc.id,
        "name": loc.name,
        "district": loc.district,
        "latitude": loc.latitude,
        "longitude": loc.longitude,
        "elevation_m": loc.elevation_m,
        "population": loc.population,
        "area_km2": loc.area_km2,
        "land_use": loc.land_use,
        "drainage_score": loc.drainage_score,
        "distance_to_river_m": loc.distance_to_river_m,
        "slope": loc.slope,
        "historical_flood_frequency": loc.historical_flood_frequency,
        "latest_reading": None
        if latest is None
        else {
            "rainfall_mm": latest.rainfall_mm,
            "forecast_rainfall_mm": latest.forecast_rainfall_mm,
            "river_level": latest.river_level,
            "soil_saturation": latest.soil_saturation,
            "timestamp": latest.timestamp.isoformat(),
        },
    }


@router.get("/locations")
def list_locations(db: Session = Depends(get_db)) -> list[dict]:
    locations = db.query(Location).order_by(Location.name).all()
    result = []
    for loc in locations:
        latest = (
            db.query(EnvironmentalReading)
            .filter(EnvironmentalReading.location_id == loc.id)
            .order_by(EnvironmentalReading.timestamp.desc())
            .first()
        )
        payload = _location_payload(loc)
        if latest:
            payload["latest_reading"] = {
                "rainfall_mm": latest.rainfall_mm,
                "forecast_rainfall_mm": latest.forecast_rainfall_mm,
                "river_level": latest.river_level,
                "soil_saturation": latest.soil_saturation,
                "timestamp": latest.timestamp.isoformat(),
            }
        result.append(payload)
    return result


@router.post("/flood/predict", response_model=PredictResponse)
def predict_flood(payload: PredictRequest, db: Session = Depends(get_db)) -> PredictResponse:
    location = None
    if payload.location_id is not None:
        location = db.get(Location, payload.location_id)
        if location is None:
            raise HTTPException(status_code=404, detail="Location not found")
    elif payload.location_name:
        location = db.query(Location).filter(Location.name == payload.location_name).first()

    weather = weather_service.get_current(payload.rainfall_mm, payload.forecast_rainfall_mm)
    river = river_service.get_current(payload.river_level)
    request = payload.model_copy(
        update={
            "rainfall_mm": weather.rainfall_mm,
            "forecast_rainfall_mm": weather.forecast_rainfall_mm,
            "river_level": river.river_level,
        }
    )

    population = location.population if location else None
    result = get_model().predict(request, population=population)
    record = FloodPrediction(
        location_id=location.id if location else None,
        probability=result["probability"],
        risk_level=result["risk_level"],
        confidence=result["confidence"],
        explanation=result["explanation"],
        contributing_factors_json=json.dumps(result["contributing_factors"]),
        input_features_json=json.dumps(result["input_features"]),
        recommended_action=result["recommended_action"],
    )
    db.add(record)
    db.commit()

    return PredictResponse(
        location_id=location.id if location else None,
        location_name=location.name if location else payload.location_name,
        probability=result["probability"],
        risk_level=result["risk_level"],
        confidence=result["confidence"],
        explanation=result["explanation"],
        contributing_factors=result["contributing_factors"],
        recommended_action=result["recommended_action"],
        potential_impact=result["potential_impact"],
        input_features=result["input_features"],
    )


@router.get("/flood/zones")
def list_zones(db: Session = Depends(get_db)) -> list[dict]:
    zones = db.query(FloodZone).all()
    output = []
    for zone in zones:
        output.append(
            {
                "id": zone.id,
                "location_id": zone.location_id,
                "name": zone.name,
                "latitude": zone.latitude,
                "longitude": zone.longitude,
                "radius_m": zone.radius_m,
                "elevation_m": zone.elevation_m,
                "rainfall_mm": zone.rainfall_mm,
                "river_level": zone.river_level,
                "drainage_score": zone.drainage_score,
                "population": zone.population,
                "flood_probability": zone.flood_probability,
                "risk_level": zone.risk_level,
                "polygon": json.loads(zone.polygon_json or "[]"),
            }
        )
    return output


@router.get("/flood/zones/{zone_id}")
def get_zone(zone_id: int, db: Session = Depends(get_db)) -> dict:
    zone = db.get(FloodZone, zone_id)
    if zone is None:
        raise HTTPException(status_code=404, detail="Zone not found")
    loc = db.get(Location, zone.location_id)
    latest_pred = (
        db.query(FloodPrediction)
        .filter(FloodPrediction.location_id == zone.location_id)
        .order_by(FloodPrediction.timestamp.desc())
        .first()
    )
    return {
        "id": zone.id,
        "name": zone.name,
        "latitude": zone.latitude,
        "longitude": zone.longitude,
        "radius_m": zone.radius_m,
        "elevation_m": zone.elevation_m,
        "rainfall_mm": zone.rainfall_mm,
        "river_level": zone.river_level,
        "drainage_score": zone.drainage_score,
        "population": zone.population,
        "flood_probability": zone.flood_probability,
        "risk_level": zone.risk_level,
        "polygon": json.loads(zone.polygon_json or "[]"),
        "location": None
        if loc is None
        else {
            "id": loc.id,
            "land_use": loc.land_use,
            "slope": loc.slope,
            "distance_to_river_m": loc.distance_to_river_m,
            "historical_flood_frequency": loc.historical_flood_frequency,
        },
        "explanation": latest_pred.explanation if latest_pred else "",
        "recommended_action": latest_pred.recommended_action if latest_pred else "",
        "contributing_factors": json.loads(latest_pred.contributing_factors_json)
        if latest_pred
        else [],
    }
