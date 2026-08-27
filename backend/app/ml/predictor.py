from __future__ import annotations

from pathlib import Path
import sys

import joblib
import numpy as np
from sklearn.ensemble import RandomForestClassifier

ROOT = Path(__file__).resolve().parent.parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.config import settings
from app.ml.explain import FEATURE_LABELS, explain_prediction
from app.ml.risk import classify_risk, potential_impact, recommended_action
from app.schemas.flood import FEATURE_NAMES, LAND_USE_CODES, PredictRequest


class FloodRiskModel:
    def __init__(self) -> None:
        self.model: RandomForestClassifier | None = None
        self.metadata: dict = {}
        self._ensure_loaded()

    def _ensure_loaded(self) -> None:
        model_path = Path(settings.model_path)
        meta_path = Path(settings.model_meta_path)
        if not model_path.exists():
            from ml.train_model import train_and_save

            train_and_save(model_path=model_path, meta_path=meta_path)
        self.model = joblib.load(model_path)
        if meta_path.exists():
            self.metadata = joblib.load(meta_path)
        else:
            self.metadata = {}

    def vectorize(self, request: PredictRequest) -> np.ndarray:
        land_code = LAND_USE_CODES[request.land_use]
        values = [
            request.rainfall_mm,
            request.forecast_rainfall_mm,
            request.river_level,
            request.elevation_m,
            request.drainage_score,
            request.historical_flood_frequency,
            request.soil_saturation,
            request.population_density,
            request.distance_to_river,
            request.slope,
            land_code,
        ]
        return np.array(values, dtype=float)

    def predict(self, request: PredictRequest, population: int | None = None) -> dict:
        if self.model is None:
            self._ensure_loaded()
        assert self.model is not None

        vector = self.vectorize(request)
        proba = float(self.model.predict_proba(vector.reshape(1, -1))[0][1])
        proba = max(0.0, min(1.0, proba))
        risk = classify_risk(proba)
        importances = self.metadata.get("feature_importances") or {
            name: float(imp) for name, imp in zip(FEATURE_NAMES, self.model.feature_importances_)
        }
        factors, explanation = explain_prediction(request, vector, proba, importances)
        tree_std = 0.0
        if hasattr(self.model, "estimators_"):
            votes = [est.predict_proba(vector.reshape(1, -1))[0][1] for est in self.model.estimators_[:40]]
            tree_std = float(np.std(votes))
        confidence = max(0.45, min(0.97, 1.0 - tree_std))

        return {
            "probability": round(proba, 4),
            "risk_level": risk,
            "confidence": round(confidence, 3),
            "explanation": explanation,
            "contributing_factors": factors,
            "recommended_action": recommended_action(risk),
            "potential_impact": potential_impact(risk, population),
            "input_features": {
                "rainfall_mm": request.rainfall_mm,
                "forecast_rainfall_mm": request.forecast_rainfall_mm,
                "river_level": request.river_level,
                "elevation_m": request.elevation_m,
                "drainage_score": request.drainage_score,
                "historical_flood_frequency": request.historical_flood_frequency,
                "soil_saturation": request.soil_saturation,
                "population_density": request.population_density,
                "distance_to_river": request.distance_to_river,
                "slope": request.slope,
                "land_use": request.land_use,
            },
            "feature_labels": FEATURE_LABELS,
        }


_model: FloodRiskModel | None = None


def get_model() -> FloodRiskModel:
    global _model
    if _model is None:
        _model = FloodRiskModel()
    return _model
