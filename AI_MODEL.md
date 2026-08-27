# AI model

## Task

Estimate **flood probability** for a neighbourhood from environmental and geographic features, then classify:

| Probability | Risk |
| --- | --- |
| 0–25% | LOW |
| 25–50% | MODERATE |
| 50–75% | HIGH |
| 75–100% | EXTREME |

Thresholds are configurable in backend settings (`RISK_LOW_MAX`, `RISK_MODERATE_MAX`, `RISK_HIGH_MAX`).

## Features

- rainfall_mm
- forecast_rainfall_mm
- river_level
- elevation_m
- drainage_score
- historical_flood_frequency
- soil_saturation
- population_density
- distance_to_river
- slope
- land_use_code

## Training data

Because a complete labelled public dataset for every Kochi neighbourhood is not bundled, the project generates a **realistic synthetic dataset** (`backend/ml/generate_dataset.py`). Labels follow hydrology-inspired relationships (heavy rain, high river stage, low elevation, poor drainage, saturated soil, proximity to water) plus noise so the model must actually learn rather than copy an if/else rule.

## Algorithm

`sklearn.ensemble.RandomForestClassifier`

Why this model:

- Strong tabular performance for mixed physical features
- Native probability estimates (`predict_proba`)
- Global feature importances for explainability
- Fast to train locally without GPU or paid APIs

Default hyperparameters: 220 trees, max depth 12, balanced subsample class weights.

Artifacts:

- `backend/ml/models/flood_risk_model.joblib`
- `backend/ml/models/model_metadata.joblib`
- `backend/ml/models/flood_risk_model.metrics.json`

## Explainability

Each prediction reports:

1. Ranked contributing factors (bar-style impact scores)
2. Whether each factor increases or decreases risk versus a safer baseline
3. A sentence such as: *“Flood risk is high primarily because of heavy rainfall, elevated river levels, low elevation, and poor drainage conditions.”*

This is a practical local explanation (importance × signed deviation from a safe baseline). It is not a formal causal claim.

## What this is not

The model is **not** a hydrodynamic flood-inundation simulator. It does not guarantee correctness and must not be presented as an official warning.
