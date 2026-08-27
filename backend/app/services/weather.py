"""Weather data service abstraction. Demo implementation is the default."""

from __future__ import annotations

from dataclasses import dataclass

from app.config import settings


@dataclass
class WeatherSnapshot:
    rainfall_mm: float
    forecast_rainfall_mm: float
    source: str


class WeatherService:
    def get_current(self, rainfall_mm: float, forecast_rainfall_mm: float) -> WeatherSnapshot:
        if settings.weather_api_url and settings.weather_api_key:
            # Reserved for a future live weather adapter. Never required at runtime.
            return WeatherSnapshot(rainfall_mm, forecast_rainfall_mm, source="live")
        return WeatherSnapshot(rainfall_mm, forecast_rainfall_mm, source="demo")


weather_service = WeatherService()
