from __future__ import annotations

from sqlalchemy.orm import Session

from app.models.entities import FloodZone, Shelter
from app.services.routing import routing_service
from app.utils import haversine_km, risk_rank


def shelter_availability(shelter: Shelter) -> str:
    if shelter.safety_status.upper() != "SAFE":
        return "UNSAFE"
    remaining = shelter.capacity - shelter.occupancy
    if remaining <= 0:
        return "FULL"
    if remaining / max(shelter.capacity, 1) < 0.10:
        return "LIMITED"
    return "YES"


class EvacuationService:
    def nearby_shelters(
        self,
        db: Session,
        lat: float,
        lon: float,
        limit: int = 8,
        people_count: int = 1,
    ) -> list[dict]:
        shelters = db.query(Shelter).all()
        ranked: list[dict] = []
        for shelter in shelters:
            distance = haversine_km(lat, lon, shelter.latitude, shelter.longitude)
            remaining = max(0, shelter.capacity - shelter.occupancy)
            availability = shelter_availability(shelter)
            zone = (
                db.query(FloodZone)
                .filter(
                    FloodZone.latitude.between(shelter.latitude - 0.03, shelter.latitude + 0.03),
                    FloodZone.longitude.between(shelter.longitude - 0.03, shelter.longitude + 0.03),
                )
                .all()
            )
            local_risk = "LOW"
            if zone:
                local_risk = max(zone, key=lambda z: z.flood_probability).risk_level
            occupancy_ratio = shelter.occupancy / max(shelter.capacity, 1)
            score = (
                distance * 0.9
                + occupancy_ratio * 2.4
                + risk_rank(local_risk) * 1.3
                + (0 if remaining >= people_count else 8)
                + (0 if availability == "YES" else 2.5)
            )
            ranked.append(
                {
                    "id": shelter.id,
                    "name": shelter.name,
                    "latitude": shelter.latitude,
                    "longitude": shelter.longitude,
                    "capacity": shelter.capacity,
                    "occupancy": shelter.occupancy,
                    "remaining": remaining,
                    "available": availability,
                    "safety_status": shelter.safety_status,
                    "shelter_type": shelter.shelter_type,
                    "contact": shelter.contact,
                    "distance_km": round(distance, 2),
                    "local_risk": local_risk,
                    "score": round(score, 3),
                    "can_accept": remaining >= people_count and availability != "UNSAFE",
                }
            )
        ranked.sort(key=lambda item: (not item["can_accept"], item["score"]))
        return ranked[:limit]

    def recommend(self, db: Session, lat: float, lon: float, people_count: int = 1) -> dict:
        candidates = self.nearby_shelters(db, lat, lon, limit=6, people_count=people_count)
        usable = [c for c in candidates if c["can_accept"]] or candidates
        if not usable:
            return {
                "origin": {"latitude": lat, "longitude": lon},
                "recommended_shelter": None,
                "priority": "NONE",
                "message": "No shelters are registered in the demo region.",
                "routes": [],
                "alternatives": [],
            }

        best = None
        best_routes: list[dict] = []
        for shelter in usable:
            compared = routing_service.compare_routes(
                db, lat, lon, shelter["latitude"], shelter["longitude"]
            )
            if not compared:
                straight = haversine_km(lat, lon, shelter["latitude"], shelter["longitude"])
                compared_payload = [
                    {
                        "label": "direct",
                        "coordinates": [[lat, lon], [shelter["latitude"], shelter["longitude"]]],
                        "distance_km": round(straight, 2),
                        "travel_minutes": max(4, int(straight / 0.35)),
                        "risk_level": shelter["local_risk"],
                        "recommendation": "SAFER" if shelter["local_risk"] in {"LOW", "MODERATE"} else "NOT SAFE",
                        "flooded_edges": 0,
                    }
                ]
            else:
                compared_payload = [
                    {
                        "label": route.edge_names[0] if route.edge_names else "route",
                        "coordinates": route.coordinates,
                        "distance_km": route.distance_km,
                        "travel_minutes": max(4, int(route.distance_km / 0.35)),
                        "risk_level": route.risk_level,
                        "recommendation": route.recommendation,
                        "flooded_edges": route.flooded_edges,
                    }
                    for route in compared
                ]
            safer = next((r for r in compared_payload if r["recommendation"] == "SAFER"), compared_payload[0])
            combined = shelter["score"] + (0 if safer["recommendation"] == "SAFER" else 4) + safer["distance_km"] * 0.2
            if best is None or combined < best[0]:
                best = (combined, shelter, compared_payload, safer)

        assert best is not None
        _, shelter, routes, chosen = best
        remaining = shelter["remaining"]
        if remaining <= 0:
            priority = "WAITLIST"
        elif people_count > remaining:
            priority = "SPLIT_GROUPS"
        elif shelter["available"] == "LIMITED":
            priority = "HIGH"
        else:
            priority = "NORMAL"

        message = (
            f"Evacuate toward {shelter['name']} using the {chosen['label']} route "
            f"({chosen['distance_km']} km, ~{chosen['travel_minutes']} min). "
            f"Shelter availability: {shelter['available']}."
        )
        return {
            "origin": {"latitude": lat, "longitude": lon, "people_count": people_count},
            "recommended_shelter": shelter,
            "priority": priority,
            "message": message,
            "chosen_route": chosen,
            "routes": routes,
            "alternatives": [c for c in candidates if c["id"] != shelter["id"]][:4],
        }


evacuation_service = EvacuationService()
