from shapely import wkb
from shapely.geometry import shape, mapping
from shapely.validation import make_valid
from geoalchemy2.shape import to_shape, from_shape
from geoalchemy2.elements import WKBElement
import json
from typing import Any


class GeometryService:
    """Service for geometry validation, conversion, and processing."""

    @staticmethod
    def geojson_to_wkb(geojson: dict) -> WKBElement:
        """Convert GeoJSON geometry to PostGIS WKBElement."""
        geom = shape(geojson)

        # Ensure it's a MultiPolygon
        if geom.geom_type == "Polygon":
            from shapely.geometry import MultiPolygon
            geom = MultiPolygon([geom])

        # Validate and fix if necessary
        if not geom.is_valid:
            geom = make_valid(geom)

        return from_shape(geom, srid=4326)

    @staticmethod
    def wkb_to_geojson(wkb_element: WKBElement) -> dict:
        """Convert PostGIS WKBElement to GeoJSON geometry."""
        geom = to_shape(wkb_element)
        return mapping(geom)

    @staticmethod
    def validate_geojson(geojson: dict) -> tuple[bool, str | None]:
        """Validate a GeoJSON geometry. Returns (is_valid, error_message)."""
        try:
            geom = shape(geojson)
            if not geom.is_valid:
                return False, f"Invalid geometry: {geom.is_valid_reason}"
            if geom.is_empty:
                return False, "Geometry is empty"
            return True, None
        except Exception as e:
            return False, str(e)

    @staticmethod
    def parse_geojson_file(content: str) -> list[dict[str, Any]]:
        """
        Parse a GeoJSON file (FeatureCollection or single Feature).
        Returns a list of features with geometry and properties.
        """
        data = json.loads(content)

        if data.get("type") == "FeatureCollection":
            return data.get("features", [])
        elif data.get("type") == "Feature":
            return [data]
        elif data.get("type") in ("Polygon", "MultiPolygon"):
            # Raw geometry, wrap in feature
            return [{"type": "Feature", "geometry": data, "properties": {}}]
        else:
            raise ValueError(f"Unsupported GeoJSON type: {data.get('type')}")
