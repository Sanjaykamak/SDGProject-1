"""Seed the SQLite database with a realistic Kochi / Ernakulam demo region."""

from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone

from sqlalchemy.orm import Session

from app.models.entities import (
    Alert,
    EnvironmentalReading,
    FloodPrediction,
    FloodZone,
    HistoricalFlood,
    Location,
    Road,
    RoadNode,
    Shelter,
    User,
)
from app.utils import haversine_km, zone_polygon

LOCATIONS = [
    {
        "name": "Fort Kochi",
        "latitude": 9.9658,
        "longitude": 76.2422,
        "elevation_m": 2.4,
        "population": 18500,
        "area_km2": 2.1,
        "land_use": "mixed",
        "drainage_score": 4.2,
        "distance_to_river_m": 180,
        "slope": 0.8,
        "historical_flood_frequency": 6.5,
    },
    {
        "name": "Mattancherry",
        "latitude": 9.9578,
        "longitude": 76.2553,
        "elevation_m": 2.1,
        "population": 22100,
        "area_km2": 1.8,
        "land_use": "residential",
        "drainage_score": 3.8,
        "distance_to_river_m": 120,
        "slope": 0.6,
        "historical_flood_frequency": 7.2,
    },
    {
        "name": "Willingdon Island",
        "latitude": 9.9504,
        "longitude": 76.2678,
        "elevation_m": 1.8,
        "population": 4200,
        "area_km2": 3.4,
        "land_use": "industrial",
        "drainage_score": 5.0,
        "distance_to_river_m": 40,
        "slope": 0.4,
        "historical_flood_frequency": 5.8,
    },
    {
        "name": "Marine Drive",
        "latitude": 9.9734,
        "longitude": 76.2771,
        "elevation_m": 2.8,
        "population": 9800,
        "area_km2": 1.2,
        "land_use": "commercial",
        "drainage_score": 5.4,
        "distance_to_river_m": 60,
        "slope": 0.7,
        "historical_flood_frequency": 4.6,
    },
    {
        "name": "Ernakulam South",
        "latitude": 9.9686,
        "longitude": 76.2912,
        "elevation_m": 4.6,
        "population": 31200,
        "area_km2": 2.4,
        "land_use": "commercial",
        "drainage_score": 6.1,
        "distance_to_river_m": 650,
        "slope": 1.4,
        "historical_flood_frequency": 3.1,
    },
    {
        "name": "Thevara",
        "latitude": 9.9418,
        "longitude": 76.2986,
        "elevation_m": 3.2,
        "population": 16400,
        "area_km2": 2.0,
        "land_use": "residential",
        "drainage_score": 4.5,
        "distance_to_river_m": 220,
        "slope": 1.1,
        "historical_flood_frequency": 5.4,
    },
    {
        "name": "Kadavanthra",
        "latitude": 9.9664,
        "longitude": 76.3048,
        "elevation_m": 5.2,
        "population": 19800,
        "area_km2": 1.7,
        "land_use": "residential",
        "drainage_score": 6.4,
        "distance_to_river_m": 1100,
        "slope": 1.8,
        "historical_flood_frequency": 2.4,
    },
    {
        "name": "Vyttila",
        "latitude": 9.9678,
        "longitude": 76.3224,
        "elevation_m": 4.1,
        "population": 24600,
        "area_km2": 2.6,
        "land_use": "mixed",
        "drainage_score": 4.0,
        "distance_to_river_m": 380,
        "slope": 1.0,
        "historical_flood_frequency": 6.8,
    },
    {
        "name": "Panampilly Nagar",
        "latitude": 9.9592,
        "longitude": 76.2954,
        "elevation_m": 5.8,
        "population": 14200,
        "area_km2": 1.5,
        "land_use": "residential",
        "drainage_score": 7.1,
        "distance_to_river_m": 900,
        "slope": 2.0,
        "historical_flood_frequency": 1.8,
    },
    {
        "name": "Kaloor",
        "latitude": 10.0003,
        "longitude": 76.2948,
        "elevation_m": 7.4,
        "population": 27500,
        "area_km2": 2.3,
        "land_use": "commercial",
        "drainage_score": 6.8,
        "distance_to_river_m": 1400,
        "slope": 2.2,
        "historical_flood_frequency": 2.1,
    },
    {
        "name": "Palarivattom",
        "latitude": 10.0046,
        "longitude": 76.3102,
        "elevation_m": 8.1,
        "population": 22100,
        "area_km2": 2.0,
        "land_use": "mixed",
        "drainage_score": 6.2,
        "distance_to_river_m": 1600,
        "slope": 2.5,
        "historical_flood_frequency": 2.0,
    },
    {
        "name": "Edappally",
        "latitude": 10.0264,
        "longitude": 76.3086,
        "elevation_m": 6.8,
        "population": 33400,
        "area_km2": 3.1,
        "land_use": "residential",
        "drainage_score": 5.3,
        "distance_to_river_m": 900,
        "slope": 1.6,
        "historical_flood_frequency": 3.7,
    },
    {
        "name": "Kakkanad",
        "latitude": 10.0158,
        "longitude": 76.3418,
        "elevation_m": 11.4,
        "population": 28600,
        "area_km2": 4.2,
        "land_use": "commercial",
        "drainage_score": 7.4,
        "distance_to_river_m": 2100,
        "slope": 3.4,
        "historical_flood_frequency": 1.4,
    },
    {
        "name": "Infopark",
        "latitude": 10.0112,
        "longitude": 76.3634,
        "elevation_m": 12.8,
        "population": 8900,
        "area_km2": 2.8,
        "land_use": "commercial",
        "drainage_score": 8.1,
        "distance_to_river_m": 2400,
        "slope": 3.8,
        "historical_flood_frequency": 0.9,
    },
    {
        "name": "Thrippunithura",
        "latitude": 9.9456,
        "longitude": 76.3512,
        "elevation_m": 9.6,
        "population": 19800,
        "area_km2": 3.6,
        "land_use": "residential",
        "drainage_score": 6.0,
        "distance_to_river_m": 1500,
        "slope": 2.8,
        "historical_flood_frequency": 2.6,
    },
    {
        "name": "Eloor",
        "latitude": 10.0724,
        "longitude": 76.3018,
        "elevation_m": 3.4,
        "population": 17200,
        "area_km2": 3.8,
        "land_use": "industrial",
        "drainage_score": 3.6,
        "distance_to_river_m": 90,
        "slope": 0.9,
        "historical_flood_frequency": 7.8,
    },
    {
        "name": "Cheranalloor",
        "latitude": 10.0586,
        "longitude": 76.2784,
        "elevation_m": 2.6,
        "population": 12800,
        "area_km2": 2.2,
        "land_use": "residential",
        "drainage_score": 3.9,
        "distance_to_river_m": 150,
        "slope": 0.7,
        "historical_flood_frequency": 6.9,
    },
    {
        "name": "Varapuzha",
        "latitude": 10.0752,
        "longitude": 76.2648,
        "elevation_m": 1.6,
        "population": 9600,
        "area_km2": 4.8,
        "land_use": "wetland",
        "drainage_score": 2.8,
        "distance_to_river_m": 30,
        "slope": 0.3,
        "historical_flood_frequency": 8.6,
    },
    {
        "name": "Aluva",
        "latitude": 10.1076,
        "longitude": 76.3514,
        "elevation_m": 8.2,
        "population": 25400,
        "area_km2": 3.4,
        "land_use": "mixed",
        "drainage_score": 5.1,
        "distance_to_river_m": 80,
        "slope": 2.1,
        "historical_flood_frequency": 7.4,
    },
    {
        "name": "Nedumbassery",
        "latitude": 10.1550,
        "longitude": 76.3911,
        "elevation_m": 9.8,
        "population": 11200,
        "area_km2": 5.1,
        "land_use": "mixed",
        "drainage_score": 6.6,
        "distance_to_river_m": 420,
        "slope": 2.4,
        "historical_flood_frequency": 3.3,
    },
]

SHELTERS = [
    {"name": "Community Shelter Fort Kochi", "latitude": 9.9688, "longitude": 76.2488, "capacity": 500, "occupancy": 180, "type": "community", "near": "Fort Kochi"},
    {"name": "Ernakulam Town Hall Shelter", "latitude": 9.9816, "longitude": 76.2884, "capacity": 800, "occupancy": 240, "type": "community", "near": "Ernakulam South"},
    {"name": "Kaloor Indoor Stadium Shelter", "latitude": 10.0009, "longitude": 76.2994, "capacity": 1200, "occupancy": 410, "type": "stadium", "near": "Kaloor"},
    {"name": "Vyttila Mobility Hub Shelter", "latitude": 9.9698, "longitude": 76.3201, "capacity": 350, "occupancy": 295, "type": "transit", "near": "Vyttila"},
    {"name": "Kakkanad Civil Station Shelter", "latitude": 10.0184, "longitude": 76.3388, "capacity": 600, "occupancy": 90, "type": "government", "near": "Kakkanad"},
    {"name": "Infopark Campus Shelter", "latitude": 10.0136, "longitude": 76.3610, "capacity": 450, "occupancy": 40, "type": "campus", "near": "Infopark"},
    {"name": "Aluva Municipal Shelter", "latitude": 10.1108, "longitude": 76.3552, "capacity": 520, "occupancy": 210, "type": "community", "near": "Aluva"},
    {"name": "Thrippunithura Palace Ground Shelter", "latitude": 9.9488, "longitude": 76.3484, "capacity": 400, "occupancy": 70, "type": "community", "near": "Thrippunithura"},
    {"name": "Edappally Church Hall Shelter", "latitude": 10.0278, "longitude": 76.3072, "capacity": 280, "occupancy": 95, "type": "community", "near": "Edappally"},
    {"name": "Airport Emergency Shelter", "latitude": 10.1522, "longitude": 76.3854, "capacity": 700, "occupancy": 55, "type": "emergency", "near": "Nedumbassery"},
    {"name": "Panampilly Community Centre", "latitude": 9.9610, "longitude": 76.2978, "capacity": 220, "occupancy": 30, "type": "community", "near": "Panampilly Nagar"},
    {"name": "Eloor Industrial Safe House", "latitude": 10.0768, "longitude": 76.3088, "capacity": 300, "occupancy": 260, "type": "industrial", "near": "Eloor"},
]

SCENARIO_PROFILES = {
    "normal": {
        "rain_mult": 0.22,
        "forecast_mult": 0.20,
        "river_add": -1.8,
        "soil": 0.28,
        "label": "Normal Conditions",
    },
    "heavy_rainfall": {
        "rain_mult": 0.72,
        "forecast_mult": 0.55,
        "river_add": -0.1,
        "soil": 0.58,
        "label": "Heavy Rainfall",
    },
    "river_overflow": {
        "rain_mult": 0.52,
        "forecast_mult": 0.42,
        "river_add": 2.4,
        "soil": 0.70,
        "label": "River Overflow",
    },
    "extreme_flood": {
        "rain_mult": 1.20,
        "forecast_mult": 0.95,
        "river_add": 3.5,
        "soil": 0.90,
        "label": "Extreme Flood",
    },
}


def _base_rain(loc: dict) -> float:
    return 28 + max(0.0, 9.0 - loc["elevation_m"]) * 4.5 + loc["historical_flood_frequency"] * 5.5


def _base_river(loc: dict) -> float:
    proximity = max(0.0, 1.0 - loc["distance_to_river_m"] / 2500.0)
    return 2.1 + proximity * 3.2 + max(0.0, 6.0 - loc["elevation_m"]) * 0.10


def seed_if_empty(db: Session) -> None:
    if db.query(Location).count() > 0:
        return
    seed_all(db, scenario="heavy_rainfall")


def seed_all(db: Session, scenario: str = "heavy_rainfall") -> None:
    db.query(Alert).delete()
    db.query(FloodPrediction).delete()
    db.query(EnvironmentalReading).delete()
    db.query(HistoricalFlood).delete()
    db.query(FloodZone).delete()
    db.query(Road).delete()
    db.query(RoadNode).delete()
    db.query(Shelter).delete()
    db.query(Location).delete()
    db.query(User).delete()
    db.commit()

    users = [
        User(username="analyst", display_name="Flood Analyst", role="analyst"),
        User(username="operator", display_name="Emergency Operator", role="operator"),
        User(username="planner", display_name="City Planner", role="planner"),
    ]
    db.add_all(users)

    locations: list[Location] = []
    specs: dict[str, dict] = {}
    for item in LOCATIONS:
        loc = Location(district="Ernakulam", **item)
        db.add(loc)
        locations.append(loc)
        specs[item["name"]] = item
    db.flush()

    loc_by_name = {loc.name: loc for loc in locations}
    profile = SCENARIO_PROFILES.get(scenario, SCENARIO_PROFILES["heavy_rainfall"])

    now = datetime.now(timezone.utc)
    for loc in locations:
        spec = specs[loc.name]
        rain = max(4.0, _base_rain(spec) * profile["rain_mult"])
        forecast = max(2.0, rain * profile["forecast_mult"])
        river = max(0.4, _base_river(spec) + profile["river_add"])
        soil = profile["soil"]
        for days in range(14, -1, -1):
            wave = 0.75 + 0.25 * ((14 - days) / 14)
            db.add(
                EnvironmentalReading(
                    location_id=loc.id,
                    timestamp=now - timedelta(days=days),
                    rainfall_mm=round(rain * wave * (0.7 + 0.08 * ((days * 3) % 5)), 1),
                    forecast_rainfall_mm=round(forecast * wave, 1),
                    river_level=round(river * (0.82 + 0.12 * wave), 2),
                    soil_saturation=round(min(0.99, soil * (0.7 + 0.3 * wave)), 3),
                    source="demo",
                )
            )
        radius = 650 + loc.area_km2 * 80
        db.add(
            FloodZone(
                location_id=loc.id,
                name=loc.name,
                latitude=loc.latitude,
                longitude=loc.longitude,
                radius_m=radius,
                elevation_m=loc.elevation_m,
                rainfall_mm=round(rain, 1),
                river_level=round(river, 2),
                drainage_score=loc.drainage_score,
                population=loc.population,
                flood_probability=0.0,
                risk_level="LOW",
                polygon_json=json.dumps(zone_polygon(loc.latitude, loc.longitude, radius)),
            )
        )

    for item in SHELTERS:
        near = loc_by_name.get(item["near"])
        remaining_ratio = 1 - item["occupancy"] / item["capacity"]
        safety = "SAFE" if remaining_ratio > 0.02 else "WATCH"
        db.add(
            Shelter(
                name=item["name"],
                latitude=item["latitude"],
                longitude=item["longitude"],
                capacity=item["capacity"],
                occupancy=item["occupancy"],
                safety_status=safety,
                shelter_type=item["type"],
                contact="+91-484-23{:04d}".format(abs(hash(item["name"])) % 10000),
                nearest_location_id=near.id if near else None,
            )
        )

    nodes: dict[str, RoadNode] = {}
    for loc in locations:
        node = RoadNode(name=loc.name, latitude=loc.latitude, longitude=loc.longitude, location_id=loc.id)
        db.add(node)
        nodes[loc.name] = node
    extra = [
        ("Venduruthy Junction", 9.9560, 76.2820),
        ("MG Road Junction", 9.9788, 76.2854),
        ("NH Bypass North", 10.0400, 76.3280),
        ("Periyar Bridge", 10.0900, 76.3300),
    ]
    for name, lat, lon in extra:
        node = RoadNode(name=name, latitude=lat, longitude=lon)
        db.add(node)
        nodes[name] = node
    db.flush()

    connections = [
        ("Fort Kochi", "Mattancherry"),
        ("Mattancherry", "Willingdon Island"),
        ("Willingdon Island", "Marine Drive"),
        ("Marine Drive", "Ernakulam South"),
        ("Ernakulam South", "Kadavanthra"),
        ("Kadavanthra", "Vyttila"),
        ("Ernakulam South", "Panampilly Nagar"),
        ("Panampilly Nagar", "Thevara"),
        ("Thevara", "Willingdon Island"),
        ("Ernakulam South", "Kaloor"),
        ("Kaloor", "Palarivattom"),
        ("Palarivattom", "Edappally"),
        ("Edappally", "Kakkanad"),
        ("Kakkanad", "Infopark"),
        ("Vyttila", "Thrippunithura"),
        ("Vyttila", "Palarivattom"),
        ("Kadavanthra", "Panampilly Nagar"),
        ("Kaloor", "Edappally"),
        ("Edappally", "Cheranalloor"),
        ("Cheranalloor", "Eloor"),
        ("Eloor", "Varapuzha"),
        ("Eloor", "Aluva"),
        ("Aluva", "Nedumbassery"),
        ("Kakkanad", "Aluva"),
        ("Fort Kochi", "Marine Drive"),
        ("Marine Drive", "MG Road Junction"),
        ("MG Road Junction", "Ernakulam South"),
        ("MG Road Junction", "Kaloor"),
        ("Willingdon Island", "Venduruthy Junction"),
        ("Venduruthy Junction", "Thevara"),
        ("Venduruthy Junction", "Ernakulam South"),
        ("Edappally", "NH Bypass North"),
        ("NH Bypass North", "Kakkanad"),
        ("NH Bypass North", "Aluva"),
        ("Aluva", "Periyar Bridge"),
        ("Periyar Bridge", "Eloor"),
        ("Vyttila", "Kakkanad"),
        ("Thrippunithura", "Infopark"),
    ]

    high_risk_roads = {
        ("Fort Kochi", "Mattancherry"),
        ("Mattancherry", "Willingdon Island"),
        ("Thevara", "Willingdon Island"),
        ("Cheranalloor", "Eloor"),
        ("Eloor", "Varapuzha"),
        ("Eloor", "Aluva"),
        ("Aluva", "Periyar Bridge"),
        ("Vyttila", "Kadavanthra"),
    }
    flooded_if_extreme = {
        ("Fort Kochi", "Mattancherry"),
        ("Eloor", "Varapuzha"),
        ("Thevara", "Willingdon Island"),
    }

    for a, b in connections:
        na, nb = nodes[a], nodes[b]
        length = haversine_km(na.latitude, na.longitude, nb.latitude, nb.longitude)
        pair = (a, b)
        pair_rev = (b, a)
        risk = "LOW"
        flooded = False
        if pair in high_risk_roads or pair_rev in high_risk_roads:
            risk = "HIGH" if scenario in {"river_overflow", "extreme_flood"} else "MODERATE"
        if scenario == "extreme_flood" and (pair in flooded_if_extreme or pair_rev in flooded_if_extreme):
            flooded = True
            risk = "EXTREME"
        if scenario == "normal":
            risk = "LOW"
            flooded = False
        db.add(
            Road(
                name=f"{a} – {b}",
                from_node_id=na.id,
                to_node_id=nb.id,
                from_lat=na.latitude,
                from_lon=na.longitude,
                to_lat=nb.latitude,
                to_lon=nb.longitude,
                length_km=round(max(0.4, length), 2),
                is_flooded=flooded,
                risk_level=risk,
                accessible=not flooded,
            )
        )

    events = [
        ("Aluva", "2018-08-16", 312, 9.8, "EXTREME", 18000, 72, "Periyar overflow during the 2018 Kerala floods."),
        ("Varapuzha", "2018-08-17", 286, 8.4, "EXTREME", 7200, 96, "Backwater inundation isolated wetland settlements."),
        ("Eloor", "2018-08-16", 274, 9.1, "EXTREME", 11000, 80, "Industrial belt flooding along the riverbank."),
        ("Vyttila", "2018-08-15", 198, 6.4, "HIGH", 14000, 36, "Canal overflow around the mobility hub."),
        ("Fort Kochi", "2019-10-08", 164, 5.2, "HIGH", 6400, 24, "Tidal surge combined with monsoon rain."),
        ("Mattancherry", "2019-10-08", 171, 5.4, "HIGH", 8100, 28, "Heritage quarter street flooding."),
        ("Thevara", "2021-10-21", 142, 4.8, "MODERATE", 4300, 18, "Localized flooding near canal locks."),
        ("Cheranalloor", "2021-10-20", 188, 6.1, "HIGH", 3900, 30, "Riverbank overtopping."),
        ("Edappally", "2022-07-12", 121, 4.1, "MODERATE", 5100, 14, "Urban drainage surcharge."),
        ("Nedumbassery", "2018-08-15", 210, 6.8, "HIGH", 2600, 20, "Airport-area access roads inundated."),
        ("Kaloor", "2020-08-07", 96, 3.4, "MODERATE", 1800, 10, "Underpass ponding after cloudburst."),
        ("Thrippunithura", "2018-08-18", 154, 5.0, "HIGH", 4200, 22, "Canal network overflow in residential wards."),
    ]
    for name, date, rain, river, severity, affected, hours, desc in events:
        loc = loc_by_name[name]
        db.add(
            HistoricalFlood(
                location_id=loc.id,
                event_date=datetime.fromisoformat(date),
                rainfall_mm=rain,
                river_level=river,
                severity=severity,
                affected_population=affected,
                duration_hours=hours,
                description=desc,
            )
        )

    db.commit()


def refresh_zone_predictions(db: Session) -> None:
    from app.ml.predictor import get_model
    from app.models.entities import Alert, FloodPrediction
    from app.schemas.flood import PredictRequest

    model = get_model()
    db.query(Alert).delete()
    zones = db.query(FloodZone).all()
    for zone in zones:
        loc = db.get(Location, zone.location_id)
        if loc is None:
            continue
        latest = (
            db.query(EnvironmentalReading)
            .filter(EnvironmentalReading.location_id == loc.id)
            .order_by(EnvironmentalReading.timestamp.desc())
            .first()
        )
        if latest is None:
            continue
        request = PredictRequest(
            location_id=loc.id,
            location_name=loc.name,
            rainfall_mm=latest.rainfall_mm,
            forecast_rainfall_mm=latest.forecast_rainfall_mm,
            river_level=latest.river_level,
            elevation_m=loc.elevation_m,
            drainage_score=loc.drainage_score,
            historical_flood_frequency=loc.historical_flood_frequency,
            soil_saturation=latest.soil_saturation,
            population_density=loc.population / max(loc.area_km2, 0.1),
            distance_to_river=loc.distance_to_river_m,
            slope=loc.slope,
            land_use=loc.land_use,
        )
        result = model.predict(request, population=loc.population)
        zone.rainfall_mm = latest.rainfall_mm
        zone.river_level = latest.river_level
        zone.flood_probability = result["probability"]
        zone.risk_level = result["risk_level"]
        db.add(
            FloodPrediction(
                location_id=loc.id,
                probability=result["probability"],
                risk_level=result["risk_level"],
                confidence=result["confidence"],
                explanation=result["explanation"],
                contributing_factors_json=json.dumps(result["contributing_factors"]),
                input_features_json=json.dumps(result["input_features"]),
                recommended_action=result["recommended_action"],
            )
        )
        if result["risk_level"] in {"HIGH", "EXTREME"}:
            alert_type = "EXTREME RISK" if result["risk_level"] == "EXTREME" else "HIGH RISK"
            db.add(
                Alert(
                    location_id=loc.id,
                    alert_type=alert_type,
                    title=f"{result['risk_level']} flood risk — {loc.name}",
                    message=result["explanation"],
                    probability=result["probability"],
                    recommended_action=result["recommended_action"],
                    is_active=True,
                )
            )
        elif result["risk_level"] == "MODERATE":
            db.add(
                Alert(
                    location_id=loc.id,
                    alert_type="WARNING",
                    title=f"Moderate flood watch — {loc.name}",
                    message=result["explanation"],
                    probability=result["probability"],
                    recommended_action=result["recommended_action"],
                    is_active=True,
                )
            )
    db.commit()
