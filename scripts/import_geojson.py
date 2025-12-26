#!/usr/bin/env python3
"""
Import GeoJSON file exported from QGIS into the database.

Usage:
    python scripts/import_geojson.py \\
        --file rome_241bc_sicily.geojson \\
        --nation rome \\
        --region "Sicily" \\
        --start-year -241 \\
        --notes "Ceded by Carthage after First Punic War" \\
        --bibliography "Polybius 1.62" "Barrington Atlas Map 33"
"""
import argparse
import json
import sys
sys.path.insert(0, ".")

from src.database import SessionLocal
from src.models import Nation, Territory
from src.services.geometry_service import GeometryService


def import_geojson(
    file_path: str,
    nation_key: str,
    region_name: str | None,
    start_year: int,
    end_year: int | None,
    source_notes: str | None,
    bibliography: list[str] | None,
    confidence: float,
):
    db = SessionLocal()
    geometry_service = GeometryService()

    try:
        # Validate nation exists
        nation = db.query(Nation).filter(Nation.key == nation_key).first()
        if not nation:
            print(f"Error: Nation '{nation_key}' not found. Create it first.")
            sys.exit(1)

        # Read file
        with open(file_path, "r") as f:
            content = f.read()

        # Parse GeoJSON
        features = geometry_service.parse_geojson_file(content)

        if not features:
            print("No features found in file")
            sys.exit(1)

        print(f"Found {len(features)} feature(s)")

        for i, feature in enumerate(features):
            geom = feature.get("geometry")
            props = feature.get("properties", {})

            if not geom:
                print(f"Feature {i}: No geometry, skipping")
                continue

            # Validate geometry
            is_valid, error = geometry_service.validate_geojson(geom)
            if not is_valid:
                print(f"Feature {i}: Invalid geometry: {error}")
                continue

            # Use properties from file as fallback
            feat_region = region_name or props.get("region_name") or props.get("name")
            feat_notes = source_notes or props.get("source_notes") or props.get("notes")

            # Convert geometry
            wkb_geom = geometry_service.geojson_to_wkb(geom)

            # Create territory
            territory = Territory(
                nation_key=nation_key,
                region_name=feat_region,
                start_year=start_year,
                end_year=end_year,
                geometry=wkb_geom,
                source_notes=feat_notes,
                bibliography=bibliography,
                confidence=confidence,
            )

            db.add(territory)
            print(f"Feature {i}: Added territory '{feat_region}' ({start_year})")

        db.commit()
        print("Import complete!")

    except Exception as e:
        db.rollback()
        print(f"Error: {e}")
        raise
    finally:
        db.close()


def main():
    parser = argparse.ArgumentParser(description="Import GeoJSON from QGIS export")
    parser.add_argument("--file", "-f", required=True, help="Path to GeoJSON file")
    parser.add_argument("--nation", "-n", required=True, help="Nation key (e.g., 'rome')")
    parser.add_argument("--region", "-r", help="Region name (e.g., 'Sicily')")
    parser.add_argument("--start-year", "-s", type=int, required=True,
                        help="Year gained (negative for BC)")
    parser.add_argument("--end-year", "-e", type=int, help="Year lost (omit if still held)")
    parser.add_argument("--notes", help="Research notes")
    parser.add_argument("--bibliography", "-b", nargs="+", help="Source citations")
    parser.add_argument("--confidence", "-c", type=float, default=1.0,
                        help="Confidence level (0.0-1.0)")

    args = parser.parse_args()

    import_geojson(
        file_path=args.file,
        nation_key=args.nation,
        region_name=args.region,
        start_year=args.start_year,
        end_year=args.end_year,
        source_notes=args.notes,
        bibliography=args.bibliography,
        confidence=args.confidence,
    )


if __name__ == "__main__":
    main()
