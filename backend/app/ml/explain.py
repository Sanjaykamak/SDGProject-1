from __future__ import annotations

import numpy as np

from app.schemas.flood import FEATURE_NAMES, PredictRequest

FEATURE_LABELS = {
    "rainfall_mm": "Rainfall",
    "forecast_rainfall_mm": "Forecast rainfall",
    "river_level": "River level",
    "elevation_m": "Elevation",
    "drainage_score": "Drainage",
    "historical_flood_frequency": "Historical flooding",
    "soil_saturation": "Soil saturation",
    "population_density": "Population density",
    "distance_to_river": "Distance to river",
    "slope": "Slope",
    "land_use_code": "Land use",
}

# Direction: +1 means higher value increases flood risk
FEATURE_DIRECTION = {
    "rainfall_mm": 1,
    "forecast_rainfall_mm": 1,
    "river_level": 1,
    "elevation_m": -1,
    "drainage_score": -1,
    "historical_flood_frequency": 1,
    "soil_saturation": 1,
    "population_density": 1,
    "distance_to_river": -1,
    "slope": -1,
    "land_use_code": -1,
}

SAFE_BASELINE = np.array(
    [
        25.0,  # rainfall
        15.0,  # forecast
        2.2,  # river
        18.0,  # elevation
        8.0,  # drainage
        1.0,  # historical
        0.25,  # soil
        4000.0,  # density
        1800.0,  # distance
        6.0,  # slope
        3.0,  # mixed land use
    ],
    dtype=float,
)

DISPLAY_FORMATTERS = {
    "rainfall_mm": lambda v: f"{v:.0f} mm",
    "forecast_rainfall_mm": lambda v: f"{v:.0f} mm",
    "river_level": lambda v: f"{v:.1f} m",
    "elevation_m": lambda v: f"{v:.1f} m",
    "drainage_score": lambda v: f"{v:.1f} / 10",
    "historical_flood_frequency": lambda v: f"{v:.1f} events / decade",
    "soil_saturation": lambda v: f"{v * 100:.0f}%",
    "population_density": lambda v: f"{v:,.0f} / km²",
    "distance_to_river": lambda v: f"{v:,.0f} m",
    "slope": lambda v: f"{v:.1f}°",
    "land_use_code": lambda v: str(int(v)),
}


def explain_prediction(
    request: PredictRequest,
    vector: np.ndarray,
    probability: float,
    importances: dict[str, float],
) -> tuple[list[dict], str]:
    """Local explanation combining feature importance with deviation from a safe baseline."""
    contributions: list[dict] = []
    raw_scores: list[float] = []

    for i, name in enumerate(FEATURE_NAMES):
        importance = float(importances.get(name, 0.05))
        baseline = SAFE_BASELINE[i]
        delta = float(vector[i] - baseline)
        directed = delta * FEATURE_DIRECTION.get(name, 1)
        # Normalize by a typical range so units do not dominate
        typical_range = max(abs(baseline), 1.0)
        local = importance * (directed / typical_range)
        raw_scores.append(local)

    abs_total = sum(abs(s) for s in raw_scores) or 1.0
    for i, name in enumerate(FEATURE_NAMES):
        impact = abs(raw_scores[i]) / abs_total
        direction = "increases" if raw_scores[i] >= 0 else "decreases"
        formatter = DISPLAY_FORMATTERS[name]
        display = formatter(vector[i])
        if name == "land_use_code":
            display = request.land_use
        contributions.append(
            {
                "feature": name,
                "label": FEATURE_LABELS[name],
                "impact": round(float(impact), 4),
                "direction": direction,
                "display_value": display,
            }
        )

    contributions.sort(key=lambda item: item["impact"], reverse=True)
    top = [c for c in contributions if c["direction"] == "increases"][:4]
    if not top:
        top = contributions[:3]

    if probability >= 0.75:
        lead = "Flood risk is extreme"
    elif probability >= 0.50:
        lead = "Flood risk is high"
    elif probability >= 0.25:
        lead = "Flood risk is moderate"
    else:
        lead = "Flood risk is low"

    reasons = ", ".join(c["label"].lower() for c in top)
    if top:
        explanation = (
            f"{lead} primarily because of {reasons}. "
            "This estimate is produced by a trained Random Forest model and is not an official warning."
        )
    else:
        explanation = f"{lead}. Conditions are close to the model's safe baseline."

    return contributions, explanation
