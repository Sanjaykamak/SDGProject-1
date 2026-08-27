from __future__ import annotations

from app.config import settings


def classify_risk(probability: float) -> str:
    p = max(0.0, min(1.0, float(probability)))
    if p < settings.risk_low_max:
        return "LOW"
    if p < settings.risk_moderate_max:
        return "MODERATE"
    if p < settings.risk_high_max:
        return "HIGH"
    return "EXTREME"


def recommended_action(risk_level: str) -> str:
    mapping = {
        "LOW": "No evacuation needed. Continue monitoring official weather and river bulletins.",
        "MODERATE": "Prepare a go-bag, identify the nearest safe shelter, and avoid low-lying roads.",
        "HIGH": "Evacuate vulnerable people now. Move to the nearest available safe shelter using a low-risk route.",
        "EXTREME": "Begin immediate evacuation. Do not wait for further confirmation. Follow official instructions if issued.",
    }
    return mapping.get(risk_level, mapping["MODERATE"])


def potential_impact(risk_level: str, population: int | None = None) -> str:
    people = f" Approximately {population:,} residents live in this area." if population else ""
    mapping = {
        "LOW": "Localized ponding is possible. Travel delays are unlikely." + people,
        "MODERATE": "Street-level flooding may affect low-lying lanes and underpasses." + people,
        "HIGH": "Inundation of homes and arterial roads is likely. Power and water disruption possible." + people,
        "EXTREME": "Severe inundation expected. Rapid water-level rise may isolate communities." + people,
    }
    return mapping.get(risk_level, mapping["MODERATE"])
