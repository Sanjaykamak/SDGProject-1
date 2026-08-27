from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.database import SessionLocal, init_db
from app.ml.predictor import get_model
from app.seed import refresh_zone_predictions, seed_all


def main() -> None:
    init_db()
    db = SessionLocal()
    try:
        seed_all(db, scenario="heavy_rainfall")
        get_model()
        refresh_zone_predictions(db)
        print("Database initialized and demo data seeded.")
    finally:
        db.close()


if __name__ == "__main__":
    main()
