from datetime import datetime, timezone

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    username: Mapped[str] = mapped_column(String(80), unique=True, nullable=False)
    display_name: Mapped[str] = mapped_column(String(120), nullable=False)
    role: Mapped[str] = mapped_column(String(40), default="analyst")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)


class Location(Base):
    __tablename__ = "locations"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)
    district: Mapped[str] = mapped_column(String(120), default="Ernakulam")
    latitude: Mapped[float] = mapped_column(Float, nullable=False)
    longitude: Mapped[float] = mapped_column(Float, nullable=False)
    elevation_m: Mapped[float] = mapped_column(Float, nullable=False)
    population: Mapped[int] = mapped_column(Integer, default=0)
    area_km2: Mapped[float] = mapped_column(Float, default=2.0)
    land_use: Mapped[str] = mapped_column(String(40), default="residential")
    drainage_score: Mapped[float] = mapped_column(Float, default=5.0)
    distance_to_river_m: Mapped[float] = mapped_column(Float, default=800.0)
    slope: Mapped[float] = mapped_column(Float, default=2.0)
    historical_flood_frequency: Mapped[float] = mapped_column(Float, default=3.0)

    readings: Mapped[list["EnvironmentalReading"]] = relationship(back_populates="location")
    predictions: Mapped[list["FloodPrediction"]] = relationship(back_populates="location")
    alerts: Mapped[list["Alert"]] = relationship(back_populates="location")
    historical_floods: Mapped[list["HistoricalFlood"]] = relationship(back_populates="location")
    zone: Mapped["FloodZone | None"] = relationship(back_populates="location")


class EnvironmentalReading(Base):
    __tablename__ = "environmental_readings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    location_id: Mapped[int] = mapped_column(ForeignKey("locations.id"), nullable=False)
    timestamp: Mapped[datetime] = mapped_column(DateTime, default=utcnow, index=True)
    rainfall_mm: Mapped[float] = mapped_column(Float, nullable=False)
    forecast_rainfall_mm: Mapped[float] = mapped_column(Float, nullable=False)
    river_level: Mapped[float] = mapped_column(Float, nullable=False)
    soil_saturation: Mapped[float] = mapped_column(Float, nullable=False)
    source: Mapped[str] = mapped_column(String(40), default="demo")

    location: Mapped["Location"] = relationship(back_populates="readings")


class FloodPrediction(Base):
    __tablename__ = "flood_predictions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    location_id: Mapped[int | None] = mapped_column(ForeignKey("locations.id"), nullable=True)
    timestamp: Mapped[datetime] = mapped_column(DateTime, default=utcnow, index=True)
    probability: Mapped[float] = mapped_column(Float, nullable=False)
    risk_level: Mapped[str] = mapped_column(String(20), nullable=False)
    confidence: Mapped[float] = mapped_column(Float, default=0.7)
    explanation: Mapped[str] = mapped_column(Text, default="")
    contributing_factors_json: Mapped[str] = mapped_column(Text, default="[]")
    input_features_json: Mapped[str] = mapped_column(Text, default="{}")
    recommended_action: Mapped[str] = mapped_column(Text, default="")

    location: Mapped["Location | None"] = relationship(back_populates="predictions")


class FloodZone(Base):
    __tablename__ = "flood_zones"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    location_id: Mapped[int] = mapped_column(ForeignKey("locations.id"), unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    latitude: Mapped[float] = mapped_column(Float, nullable=False)
    longitude: Mapped[float] = mapped_column(Float, nullable=False)
    radius_m: Mapped[float] = mapped_column(Float, default=700.0)
    elevation_m: Mapped[float] = mapped_column(Float, nullable=False)
    rainfall_mm: Mapped[float] = mapped_column(Float, default=0.0)
    river_level: Mapped[float] = mapped_column(Float, default=0.0)
    drainage_score: Mapped[float] = mapped_column(Float, default=5.0)
    population: Mapped[int] = mapped_column(Integer, default=0)
    flood_probability: Mapped[float] = mapped_column(Float, default=0.0)
    risk_level: Mapped[str] = mapped_column(String(20), default="LOW")
    polygon_json: Mapped[str] = mapped_column(Text, default="[]")

    location: Mapped["Location"] = relationship(back_populates="zone")


class Shelter(Base):
    __tablename__ = "shelters"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    latitude: Mapped[float] = mapped_column(Float, nullable=False)
    longitude: Mapped[float] = mapped_column(Float, nullable=False)
    capacity: Mapped[int] = mapped_column(Integer, nullable=False)
    occupancy: Mapped[int] = mapped_column(Integer, default=0)
    safety_status: Mapped[str] = mapped_column(String(40), default="SAFE")
    shelter_type: Mapped[str] = mapped_column(String(40), default="community")
    contact: Mapped[str] = mapped_column(String(80), default="")
    nearest_location_id: Mapped[int | None] = mapped_column(ForeignKey("locations.id"), nullable=True)


class RoadNode(Base):
    __tablename__ = "road_nodes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    latitude: Mapped[float] = mapped_column(Float, nullable=False)
    longitude: Mapped[float] = mapped_column(Float, nullable=False)
    location_id: Mapped[int | None] = mapped_column(ForeignKey("locations.id"), nullable=True)


class Road(Base):
    __tablename__ = "roads"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    from_node_id: Mapped[int] = mapped_column(ForeignKey("road_nodes.id"), nullable=False)
    to_node_id: Mapped[int] = mapped_column(ForeignKey("road_nodes.id"), nullable=False)
    from_lat: Mapped[float] = mapped_column(Float, nullable=False)
    from_lon: Mapped[float] = mapped_column(Float, nullable=False)
    to_lat: Mapped[float] = mapped_column(Float, nullable=False)
    to_lon: Mapped[float] = mapped_column(Float, nullable=False)
    length_km: Mapped[float] = mapped_column(Float, nullable=False)
    is_flooded: Mapped[bool] = mapped_column(Boolean, default=False)
    risk_level: Mapped[str] = mapped_column(String(20), default="LOW")
    accessible: Mapped[bool] = mapped_column(Boolean, default=True)


class Alert(Base):
    __tablename__ = "alerts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    location_id: Mapped[int | None] = mapped_column(ForeignKey("locations.id"), nullable=True)
    alert_type: Mapped[str] = mapped_column(String(40), nullable=False)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    message: Mapped[str] = mapped_column(Text, nullable=False)
    probability: Mapped[float] = mapped_column(Float, default=0.0)
    recommended_action: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow, index=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    location: Mapped["Location | None"] = relationship(back_populates="alerts")


class HistoricalFlood(Base):
    __tablename__ = "historical_floods"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    location_id: Mapped[int] = mapped_column(ForeignKey("locations.id"), nullable=False)
    event_date: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    rainfall_mm: Mapped[float] = mapped_column(Float, nullable=False)
    river_level: Mapped[float] = mapped_column(Float, nullable=False)
    severity: Mapped[str] = mapped_column(String(20), nullable=False)
    affected_population: Mapped[int] = mapped_column(Integer, default=0)
    duration_hours: Mapped[int] = mapped_column(Integer, default=12)
    description: Mapped[str] = mapped_column(Text, default="")

    location: Mapped["Location"] = relationship(back_populates="historical_floods")


class UploadedDataset(Base):
    __tablename__ = "uploaded_datasets"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    filename: Mapped[str] = mapped_column(String(255), nullable=False)
    stored_path: Mapped[str] = mapped_column(String(500), nullable=False)
    uploaded_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)
    row_count: Mapped[int] = mapped_column(Integer, default=0)
    column_count: Mapped[int] = mapped_column(Integer, default=0)
    columns_json: Mapped[str] = mapped_column(Text, default="[]")
    missing_values_json: Mapped[str] = mapped_column(Text, default="{}")
