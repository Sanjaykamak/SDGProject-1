from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


BASE_DIR = Path(__file__).resolve().parent.parent
MODEL_DIR = BASE_DIR / "ml" / "models"
DATA_DIR = BASE_DIR / "data"
UPLOAD_DIR = DATA_DIR / "uploads"
DATASET_PATH = DATA_DIR / "seed" / "flood_training_dataset.csv"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "AI FloodSafe"
    app_version: str = "1.0.0"
    database_url: str = f"sqlite:///{(BASE_DIR / 'floodsafe.db').as_posix()}"
    model_path: str = str(MODEL_DIR / "flood_risk_model.joblib")
    model_meta_path: str = str(MODEL_DIR / "model_metadata.joblib")
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"

    # Risk classification thresholds (probability)
    risk_low_max: float = 0.25
    risk_moderate_max: float = 0.50
    risk_high_max: float = 0.75

    # Optional future integrations (never required)
    weather_api_url: str = ""
    weather_api_key: str = ""
    river_api_url: str = ""
    river_api_key: str = ""
    routing_api_url: str = ""
    gis_api_url: str = ""

    def cors_origin_list(self) -> list[str]:
        return [item.strip() for item in self.cors_origins.split(",") if item.strip()]


settings = Settings()
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
MODEL_DIR.mkdir(parents=True, exist_ok=True)
(DATA_DIR / "seed").mkdir(parents=True, exist_ok=True)
