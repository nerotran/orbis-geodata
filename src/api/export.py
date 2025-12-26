from fastapi import APIRouter, Depends, Query
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from typing import Optional

from src.database import get_db
from src.services.export_service import ExportService

router = APIRouter()


@router.get("/geojson")
def export_geojson(
    nation: Optional[str] = Query(None, description="Filter by nation key"),
    year: Optional[int] = Query(None, description="Get territories at this year"),
    union: bool = Query(False, description="Union geometries per nation"),
    db: Session = Depends(get_db),
):
    """
    Export territories as GeoJSON FeatureCollection.

    - nation: Filter to a specific nation
    - year: Get territories active at this year
    - union: If true, union all territories per nation (requires year)
    """
    export_service = ExportService(db)
    result = export_service.export_geojson(nation_key=nation, year=year, union=union)
    return JSONResponse(content=result)


@router.get("/full")
def export_full(db: Session = Depends(get_db)):
    """
    Export full database for Terra import.
    Includes all nations and territories with metadata.
    """
    export_service = ExportService(db)
    result = export_service.export_full()
    return JSONResponse(content=result)


@router.get("/topojson")
def export_topojson(
    nation: Optional[str] = Query(None, description="Filter by nation key"),
    year: Optional[int] = Query(None, description="Get territories at this year"),
    db: Session = Depends(get_db),
):
    """
    Export territories as TopoJSON (smaller file size).

    Note: Requires the topojson library.
    """
    import topojson

    export_service = ExportService(db)
    geojson_data = export_service.export_geojson(nation_key=nation, year=year, union=False)

    # Convert to TopoJSON
    topo = topojson.Topology(geojson_data, prequantize=True)
    result = topo.to_dict()
    result["metadata"] = geojson_data.get("metadata", {})

    return JSONResponse(content=result)
