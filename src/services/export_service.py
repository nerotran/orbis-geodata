from sqlalchemy.orm import Session
from sqlalchemy import func
from geoalchemy2.functions import ST_Union, ST_AsGeoJSON
from datetime import datetime
import json
from typing import Any, Optional

from src.models import Nation, Territory
from src.services.geometry_service import GeometryService


class ExportService:
    """Service for exporting territory data in various formats."""

    def __init__(self, db: Session):
        self.db = db
        self.geometry_service = GeometryService()

    def export_geojson(
        self,
        nation_key: Optional[str] = None,
        year: Optional[int] = None,
        union: bool = False,
    ) -> dict[str, Any]:
        """
        Export territories as GeoJSON FeatureCollection.

        Args:
            nation_key: Filter by nation
            year: Filter territories active at this year
            union: If True, union geometries per nation
        """
        if union and year is not None:
            return self._export_unioned(nation_key, year)

        return self._export_features(nation_key, year)

    def _export_features(
        self,
        nation_key: Optional[str] = None,
        year: Optional[int] = None,
    ) -> dict[str, Any]:
        """Export individual territory features."""
        query = self.db.query(Territory)

        if nation_key:
            query = query.filter(Territory.nation_key == nation_key)

        if year is not None:
            query = query.filter(
                Territory.start_year <= year,
                (Territory.end_year.is_(None)) | (Territory.end_year >= year)
            )

        territories = query.all()

        features = []
        for t in territories:
            geojson_geom = self.geometry_service.wkb_to_geojson(t.geometry)
            features.append({
                "type": "Feature",
                "geometry": geojson_geom,
                "properties": {
                    "id": t.id,
                    "nation_key": t.nation_key,
                    "region_name": t.region_name,
                    "start_year": t.start_year,
                    "end_year": t.end_year,
                    "confidence": t.confidence,
                    "bibliography": t.bibliography,
                    "source_notes": t.source_notes,
                },
            })

        return {
            "type": "FeatureCollection",
            "features": features,
            "metadata": self._build_metadata(len(features), nation_key, year),
        }

    def _export_unioned(
        self,
        nation_key: Optional[str] = None,
        year: int = 0,
    ) -> dict[str, Any]:
        """Export unioned geometries per nation for a specific year."""
        query = (
            self.db.query(
                Territory.nation_key,
                func.ST_AsGeoJSON(ST_Union(Territory.geometry)).label("geometry"),
            )
            .filter(
                Territory.start_year <= year,
                (Territory.end_year.is_(None)) | (Territory.end_year >= year)
            )
            .group_by(Territory.nation_key)
        )

        if nation_key:
            query = query.filter(Territory.nation_key == nation_key)

        results = query.all()

        # Get nation metadata
        nation_map = {
            n.key: n for n in self.db.query(Nation).all()
        }

        features = []
        for nation_key, geom_json in results:
            nation = nation_map.get(nation_key)
            features.append({
                "type": "Feature",
                "geometry": json.loads(geom_json) if geom_json else None,
                "properties": {
                    "nation_key": nation_key,
                    "display_name": nation.display_name if nation else nation_key,
                    "color": nation.color if nation else "#888888",
                    "category": nation.category if nation else None,
                },
            })

        return {
            "type": "FeatureCollection",
            "features": features,
            "metadata": self._build_metadata(len(features), nation_key, year, unioned=True),
        }

    def export_full(self) -> dict[str, Any]:
        """
        Export full database for Terra import.
        Includes nations and territories with all metadata.
        """
        nations = self.db.query(Nation).all()
        territories = self.db.query(Territory).all()

        nations_data = [
            {
                "key": n.key,
                "display_name": n.display_name,
                "color": n.color,
                "category": n.category,
                "region": n.region,
                "founded_year": n.founded_year,
                "dissolved_year": n.dissolved_year,
                "wiki_url": n.wiki_url,
            }
            for n in nations
        ]

        territories_data = [
            {
                "nation_key": t.nation_key,
                "region_name": t.region_name,
                "start_year": t.start_year,
                "end_year": t.end_year,
                "geometry": self.geometry_service.wkb_to_geojson(t.geometry),
                "confidence": t.confidence,
                "bibliography": t.bibliography,
                "source_notes": t.source_notes,
            }
            for t in territories
        ]

        # Calculate year range
        years = [t.start_year for t in territories]
        if territories:
            end_years = [t.end_year for t in territories if t.end_year]
            years.extend(end_years)

        return {
            "nations": nations_data,
            "territories": territories_data,
            "metadata": {
                "exported_at": datetime.utcnow().isoformat() + "Z",
                "total_nations": len(nations_data),
                "total_territories": len(territories_data),
                "year_range": [min(years), max(years)] if years else None,
            },
        }

    def _build_metadata(
        self,
        count: int,
        nation_key: Optional[str],
        year: Optional[int],
        unioned: bool = False,
    ) -> dict[str, Any]:
        return {
            "exported_at": datetime.utcnow().isoformat() + "Z",
            "count": count,
            "filters": {
                "nation_key": nation_key,
                "year": year,
                "unioned": unioned,
            },
        }
