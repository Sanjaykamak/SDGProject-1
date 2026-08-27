"""GIS service abstraction. Uses seeded local geo features."""

from __future__ import annotations

from sqlalchemy.orm import Session

from app.models.entities import FloodZone, Location


class GisService:
    def list_zones(self, db: Session) -> list[FloodZone]:
        return db.query(FloodZone).all()

    def get_location(self, db: Session, location_id: int) -> Location | None:
        return db.get(Location, location_id)


gis_service = GisService()
