"""Generate a realistic synthetic flood-risk training dataset."""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

FEATURE_COLUMNS = [
    "rainfall_mm",
    "forecast_rainfall_mm",
    "river_level",
    "elevation_m",
    "drainage_score",
    "historical_flood_frequency",
    "soil_saturation",
    "population_density",
    "distance_to_river",
    "slope",
    "land_use_code",
]


def _physical_risk_score(df: pd.DataFrame) -> np.ndarray:
    rain = np.clip(df["rainfall_mm"] / 250.0, 0, 1.4)
    forecast = np.clip(df["forecast_rainfall_mm"] / 200.0, 0, 1.4)
    river = np.clip(df["river_level"] / 10.0, 0, 1.5)
    elev = 1.0 - np.clip(df["elevation_m"] / 40.0, 0, 1)
    drain = 1.0 - np.clip(df["drainage_score"] / 10.0, 0, 1)
    hist = np.clip(df["historical_flood_frequency"] / 10.0, 0, 1)
    soil = np.clip(df["soil_saturation"], 0, 1)
    dist = 1.0 - np.clip(df["distance_to_river"] / 3000.0, 0, 1)
    slope = 1.0 - np.clip(df["slope"] / 15.0, 0, 1)
    land_weights = np.array([0.90, 0.55, 0.40, 0.35, 0.30, 0.25])
    land = land_weights[np.clip(df["land_use_code"].astype(int), 0, 5)]

    score = (
        0.22 * rain
        + 0.10 * forecast
        + 0.18 * river
        + 0.14 * elev
        + 0.10 * drain
        + 0.08 * hist
        + 0.08 * soil
        + 0.05 * dist
        + 0.03 * slope
        + 0.02 * land
        + 0.12 * rain * river
        + 0.08 * rain * soil
        + 0.06 * river * elev
        + 0.04 * drain * rain
    )
    return score.to_numpy(dtype=float)


def generate_dataset(n_samples: int = 3500, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)

    rainfall = np.clip(rng.gamma(2.2, 45, n_samples), 0, 420)
    forecast = np.clip(rainfall * rng.uniform(0.35, 0.95, n_samples) + rng.normal(0, 12, n_samples), 0, 350)
    river_level = np.clip(2.0 + rainfall / 80.0 + rng.normal(0, 1.1, n_samples), 0.2, 14)
    elevation = np.clip(rng.lognormal(1.6, 0.7, n_samples), 0.4, 80)
    drainage = np.clip(rng.normal(5.5, 2.0, n_samples), 1, 10)
    hist_freq = np.clip(rng.gamma(2.0, 1.4, n_samples), 0, 12)
    soil = np.clip(0.25 + rainfall / 500.0 + rng.normal(0, 0.12, n_samples), 0.05, 0.99)
    pop_density = np.clip(rng.lognormal(8.7, 0.55, n_samples), 400, 28000)
    distance = np.clip(rng.lognormal(6.6, 0.85, n_samples), 20, 8000)
    slope = np.clip(rng.gamma(1.8, 1.6, n_samples), 0.2, 28)
    land_use_code = rng.integers(0, 6, n_samples)

    df = pd.DataFrame(
        {
            "rainfall_mm": rainfall.round(2),
            "forecast_rainfall_mm": forecast.round(2),
            "river_level": river_level.round(2),
            "elevation_m": elevation.round(2),
            "drainage_score": drainage.round(2),
            "historical_flood_frequency": hist_freq.round(2),
            "soil_saturation": soil.round(3),
            "population_density": pop_density.round(1),
            "distance_to_river": distance.round(1),
            "slope": slope.round(2),
            "land_use_code": land_use_code,
        }
    )

    score = _physical_risk_score(df)
    noise = rng.normal(0, 0.045, n_samples)
    probability = 1.0 / (1.0 + np.exp(-((score + noise - 0.46) * 8.5)))
    probability = np.clip(probability, 0.01, 0.99)
    flooded = (probability + rng.normal(0, 0.06, n_samples) > 0.50).astype(int)

    df["flood_probability"] = probability.round(4)
    df["flooded"] = flooded
    return df


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--samples", type=int, default=3500)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument(
        "--output",
        type=str,
        default=str(Path(__file__).resolve().parent.parent / "data" / "seed" / "flood_training_dataset.csv"),
    )
    args = parser.parse_args()
    df = generate_dataset(args.samples, args.seed)
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out, index=False)
    print(f"Wrote {len(df)} rows to {out}")
    print(df["flooded"].value_counts(normalize=True).to_dict())


if __name__ == "__main__":
    main()
