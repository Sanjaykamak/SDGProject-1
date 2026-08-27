from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.seed import SCENARIO_PROFILES, refresh_zone_predictions, seed_all

router = APIRouter()


@router.get("/demo/scenarios")
def list_scenarios() -> list[dict]:
    return [{"id": key, "label": value["label"]} for key, value in SCENARIO_PROFILES.items()]


@router.post("/demo/scenario/{scenario_id}")
def apply_scenario(scenario_id: str, db: Session = Depends(get_db)) -> dict:
    if scenario_id not in SCENARIO_PROFILES:
        raise HTTPException(status_code=404, detail="Unknown scenario")
    seed_all(db, scenario=scenario_id)
    refresh_zone_predictions(db)
    return {
        "scenario": scenario_id,
        "label": SCENARIO_PROFILES[scenario_id]["label"],
        "status": "applied",
        "message": f"Demo data refreshed for scenario: {SCENARIO_PROFILES[scenario_id]['label']}",
    }
