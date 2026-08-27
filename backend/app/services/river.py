"""River-level service abstraction with a local demo backend."""

from __future__ import annotations

from dataclasses import dataclass

from app.config import settings


@dataclass
class RiverSnapshot:
    river_level: float
    source: str


class RiverService:
    def get_current(self, river_level: float) -> RiverSnapshot:
        if settings.river_api_url and settings.river_api_key:
            return RiverSnapshot(river_level, source="live")
        return RiverSnapshot(river_level, source="demo")


river_service = RiverService()
