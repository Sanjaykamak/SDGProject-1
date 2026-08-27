"""Train the flood-risk Random Forest model and persist it with metadata."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    brier_score_loss,
    classification_report,
    roc_auc_score,
)
from sklearn.model_selection import train_test_split

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from ml.generate_dataset import FEATURE_COLUMNS, generate_dataset


def train_and_save(
    dataset_path: Path | None = None,
    model_path: Path | None = None,
    meta_path: Path | None = None,
    seed: int = 42,
) -> dict:
    dataset_path = dataset_path or (ROOT / "data" / "seed" / "flood_training_dataset.csv")
    model_path = model_path or (ROOT / "ml" / "models" / "flood_risk_model.joblib")
    meta_path = meta_path or (ROOT / "ml" / "models" / "model_metadata.joblib")
    model_path.parent.mkdir(parents=True, exist_ok=True)

    if dataset_path.exists():
        df = pd.read_csv(dataset_path)
    else:
        df = generate_dataset(3500, seed)
        dataset_path.parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(dataset_path, index=False)

    missing = [col for col in FEATURE_COLUMNS + ["flooded"] if col not in df.columns]
    if missing:
        raise ValueError(f"Training dataset missing columns: {missing}")

    x = df[FEATURE_COLUMNS].to_numpy(dtype=float)
    y = df["flooded"].to_numpy(dtype=int)
    x_train, x_test, y_train, y_test = train_test_split(
        x, y, test_size=0.2, random_state=seed, stratify=y
    )

    model = RandomForestClassifier(
        n_estimators=220,
        max_depth=12,
        min_samples_leaf=3,
        random_state=seed,
        n_jobs=-1,
        class_weight="balanced_subsample",
    )
    model.fit(x_train, y_train)

    proba = model.predict_proba(x_test)[:, 1]
    pred = (proba >= 0.5).astype(int)
    metrics = {
        "accuracy": float(accuracy_score(y_test, pred)),
        "roc_auc": float(roc_auc_score(y_test, proba)),
        "brier": float(brier_score_loss(y_test, proba)),
        "n_train": int(len(x_train)),
        "n_test": int(len(x_test)),
        "positive_rate": float(np.mean(y)),
        "classification_report": classification_report(y_test, pred, output_dict=True),
        "feature_importances": {
            name: float(imp) for name, imp in zip(FEATURE_COLUMNS, model.feature_importances_)
        },
        "algorithm": "RandomForestClassifier",
        "feature_names": FEATURE_COLUMNS,
    }

    joblib.dump(model, model_path)
    joblib.dump(metrics, meta_path)
    json_path = model_path.with_suffix(".metrics.json")
    json_path.write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    return metrics


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset", type=str, default="")
    args = parser.parse_args()
    dataset = Path(args.dataset) if args.dataset else None
    metrics = train_and_save(dataset_path=dataset)
    print("Training complete")
    print(f"Accuracy: {metrics['accuracy']:.3f}")
    print(f"ROC-AUC:  {metrics['roc_auc']:.3f}")
    print(f"Brier:    {metrics['brier']:.3f}")


if __name__ == "__main__":
    main()
