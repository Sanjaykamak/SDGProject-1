from __future__ import annotations

import json
from pathlib import Path
from uuid import uuid4

import pandas as pd
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.config import UPLOAD_DIR
from app.database import get_db
from app.models.entities import UploadedDataset

router = APIRouter()
MAX_UPLOAD_BYTES = 5 * 1024 * 1024


def _analyze_frame(df: pd.DataFrame) -> dict:
    missing = {col: int(df[col].isna().sum()) for col in df.columns}
    numeric = df.select_dtypes(include="number")
    stats = {}
    for col in numeric.columns:
        series = numeric[col].dropna()
        if series.empty:
            continue
        stats[col] = {
            "count": int(series.count()),
            "mean": float(series.mean()),
            "std": float(series.std() or 0),
            "min": float(series.min()),
            "max": float(series.max()),
            "p50": float(series.median()),
        }
    preview = json.loads(df.head(12).fillna("").to_json(orient="records"))
    chartable = []
    for col in list(numeric.columns)[:4]:
        values = [float(v) for v in numeric[col].dropna().head(40).tolist()]
        chartable.append({"column": col, "values": values})
    return {
        "row_count": int(len(df)),
        "column_count": int(len(df.columns)),
        "columns": [{"name": col, "dtype": str(df[col].dtype)} for col in df.columns],
        "missing_values": missing,
        "statistics": stats,
        "preview": preview,
        "charts": chartable,
    }


@router.post("/data/upload")
async def upload_csv(file: UploadFile = File(...), db: Session = Depends(get_db)) -> dict:
    if not file.filename or not file.filename.lower().endswith(".csv"):
        raise HTTPException(status_code=422, detail="Only CSV files are accepted")
    raw = await file.read()
    if len(raw) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail="File exceeds 5 MB limit")
    if not raw.strip():
        raise HTTPException(status_code=422, detail="Uploaded file is empty")

    stored = UPLOAD_DIR / f"{uuid4().hex}_{Path(file.filename).name}"
    stored.write_bytes(raw)
    try:
        df = pd.read_csv(stored)
    except Exception as exc:
        stored.unlink(missing_ok=True)
        raise HTTPException(status_code=422, detail=f"Could not parse CSV: {exc}") from exc

    if df.empty or len(df.columns) == 0:
        stored.unlink(missing_ok=True)
        raise HTTPException(status_code=422, detail="CSV has no usable rows or columns")

    analysis = _analyze_frame(df)
    record = UploadedDataset(
        filename=file.filename,
        stored_path=str(stored),
        row_count=analysis["row_count"],
        column_count=analysis["column_count"],
        columns_json=json.dumps(analysis["columns"]),
        missing_values_json=json.dumps(analysis["missing_values"]),
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return {"dataset_id": record.id, "filename": record.filename, **analysis}


@router.get("/data/statistics")
def dataset_statistics(dataset_id: int | None = None, db: Session = Depends(get_db)) -> dict:
    query = db.query(UploadedDataset).order_by(UploadedDataset.uploaded_at.desc())
    if dataset_id is not None:
        record = db.get(UploadedDataset, dataset_id)
        if record is None:
            raise HTTPException(status_code=404, detail="Dataset not found")
        records = [record]
    else:
        records = query.limit(12).all()

    items = []
    for record in records:
        path = Path(record.stored_path)
        analysis = None
        if path.exists():
            try:
                analysis = _analyze_frame(pd.read_csv(path))
            except Exception as exc:
                analysis = {"error": str(exc)}
        items.append(
            {
                "id": record.id,
                "filename": record.filename,
                "uploaded_at": record.uploaded_at.isoformat(),
                "row_count": record.row_count,
                "column_count": record.column_count,
                "columns": json.loads(record.columns_json or "[]"),
                "missing_values": json.loads(record.missing_values_json or "{}"),
                "analysis": analysis,
            }
        )
    return {"datasets": items}


@router.get("/data/builtin")
def builtin_dataset() -> dict:
    from app.config import DATASET_PATH

    if not DATASET_PATH.exists():
        from ml.generate_dataset import generate_dataset

        df = generate_dataset()
        DATASET_PATH.parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(DATASET_PATH, index=False)
    else:
        df = pd.read_csv(DATASET_PATH)
    analysis = _analyze_frame(df.head(400))
    analysis["filename"] = DATASET_PATH.name
    analysis["row_count_full"] = int(len(pd.read_csv(DATASET_PATH))) if DATASET_PATH.exists() else analysis["row_count"]
    return analysis
