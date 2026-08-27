from pydantic import BaseModel, Field, field_validator

LAND_USE_VALUES = {
    "wetland",
    "agricultural",
    "residential",
    "mixed",
    "commercial",
    "industrial",
}

LAND_USE_CODES = {
    "wetland": 0,
    "agricultural": 1,
    "residential": 2,
    "mixed": 3,
    "commercial": 4,
    "industrial": 5,
}

FEATURE_NAMES = [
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


class PredictRequest(BaseModel):
    location_id: int | None = None
    location_name: str | None = None
    rainfall_mm: float = Field(120.0, ge=0, le=800)
    forecast_rainfall_mm: float = Field(40.0, ge=0, le=800)
    river_level: float = Field(4.5, ge=0, le=25)
    elevation_m: float = Field(6.0, ge=0, le=500)
    drainage_score: float = Field(5.0, ge=1, le=10)
    historical_flood_frequency: float = Field(3.0, ge=0, le=20)
    soil_saturation: float = Field(0.55, ge=0, le=1)
    population_density: float = Field(8000.0, ge=0, le=50000)
    distance_to_river: float = Field(700.0, ge=0, le=20000)
    slope: float = Field(2.0, ge=0, le=45)
    land_use: str = "residential"

    @field_validator("land_use")
    @classmethod
    def validate_land_use(cls, value: str) -> str:
        normalized = value.strip().lower()
        if normalized not in LAND_USE_VALUES:
            raise ValueError(f"land_use must be one of: {sorted(LAND_USE_VALUES)}")
        return normalized


class FactorContribution(BaseModel):
    feature: str
    label: str
    impact: float
    direction: str
    display_value: str


class PredictResponse(BaseModel):
    location_id: int | None = None
    location_name: str | None = None
    probability: float
    risk_level: str
    confidence: float
    explanation: str
    contributing_factors: list[FactorContribution]
    recommended_action: str
    potential_impact: str
    input_features: dict


class EvacuationRequest(BaseModel):
    location_id: int | None = None
    latitude: float | None = Field(default=None, ge=-90, le=90)
    longitude: float | None = Field(default=None, ge=-180, le=180)
    people_count: int = Field(1, ge=1, le=50000)


class NearbyShelterQuery(BaseModel):
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)
    limit: int = Field(8, ge=1, le=50)
