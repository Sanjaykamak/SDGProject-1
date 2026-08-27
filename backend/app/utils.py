from __future__ import annotations

from math import asin, cos, pi, radians, sin, sqrt
from typing import Any


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    radius = 6371.0
    dlat = radians(lat2 - lat1)
    dlon = radians(lon2 - lon1)
    a = sin(dlat / 2) ** 2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(dlon / 2) ** 2
    return 2 * radius * asin(sqrt(min(1.0, a)))


def risk_rank(level: str) -> int:
    return {"LOW": 0, "MODERATE": 1, "HIGH": 2, "EXTREME": 3}.get(level.upper(), 0)


def zone_polygon(lat: float, lon: float, radius_m: float, points: int = 18) -> list[list[float]]:
    coords: list[list[float]] = []
    lat_deg = radius_m / 111320.0
    lon_deg = radius_m / (111320.0 * max(0.2, cos(lat * pi / 180.0)))
    for i in range(points):
        angle = 2 * pi * i / points
        coords.append([lat + lat_deg * sin(angle), lon + lon_deg * cos(angle)])
    coords.append(coords[0])
    return coords


def json_ready(value: Any) -> Any:
    if hasattr(value, "item"):
        return value.item()
    return value
