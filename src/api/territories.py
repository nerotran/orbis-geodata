from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional

from src.database import get_db
from src.models import Nation, Territory
from src.api.schemas import (
    TerritoryCreate,
    TerritoryUpdate,
    TerritoryResponse,
    TerritoryListResponse,
)
from src.services.geometry_service import GeometryService

router = APIRouter()
geometry_service = GeometryService()


@router.get("", response_model=list[TerritoryListResponse])
def list_territories(
    nation: Optional[str] = Query(None, description="Filter by nation key"),
    year: Optional[int] = Query(None, description="Filter by year (territories active at this year)"),
    from_year: Optional[int] = Query(None, alias="from", description="Start of year range"),
    to_year: Optional[int] = Query(None, alias="to", description="End of year range"),
    db: Session = Depends(get_db),
):
    """
    List territories with optional filters.

    - nation: Filter by nation key
    - year: Get territories active at a specific year
    - from/to: Get territories active in a year range
    """
    query = db.query(Territory)

    if nation:
        query = query.filter(Territory.nation_key == nation)

    if year is not None:
        query = query.filter(
            Territory.start_year <= year,
            (Territory.end_year.is_(None)) | (Territory.end_year >= year)
        )
    elif from_year is not None or to_year is not None:
        if from_year is not None:
            query = query.filter(
                (Territory.end_year.is_(None)) | (Territory.end_year >= from_year)
            )
        if to_year is not None:
            query = query.filter(Territory.start_year <= to_year)

    territories = query.order_by(Territory.nation_key, Territory.start_year).all()

    return [
        TerritoryListResponse(
            id=t.id,
            nation_key=t.nation_key,
            region_name=t.region_name,
            start_year=t.start_year,
            end_year=t.end_year,
            confidence=t.confidence,
            created_at=t.created_at,
        )
        for t in territories
    ]


@router.get("/{territory_id}", response_model=TerritoryResponse)
def get_territory(territory_id: int, db: Session = Depends(get_db)):
    """Get a territory by ID, including geometry."""
    territory = db.query(Territory).filter(Territory.id == territory_id).first()
    if not territory:
        raise HTTPException(status_code=404, detail=f"Territory {territory_id} not found")

    return TerritoryResponse(
        id=territory.id,
        nation_key=territory.nation_key,
        region_name=territory.region_name,
        start_year=territory.start_year,
        end_year=territory.end_year,
        geometry=geometry_service.wkb_to_geojson(territory.geometry),
        source_notes=territory.source_notes,
        bibliography=territory.bibliography,
        confidence=territory.confidence,
        created_at=territory.created_at,
        updated_at=territory.updated_at,
    )


@router.post("", response_model=TerritoryResponse, status_code=201)
def create_territory(territory: TerritoryCreate, db: Session = Depends(get_db)):
    """Create a new territory."""
    # Validate nation exists
    nation = db.query(Nation).filter(Nation.key == territory.nation_key).first()
    if not nation:
        raise HTTPException(status_code=400, detail=f"Nation '{territory.nation_key}' not found")

    # Validate geometry
    is_valid, error = geometry_service.validate_geojson(territory.geometry)
    if not is_valid:
        raise HTTPException(status_code=400, detail=f"Invalid geometry: {error}")

    # Convert geometry
    wkb_geom = geometry_service.geojson_to_wkb(territory.geometry)

    db_territory = Territory(
        nation_key=territory.nation_key,
        region_name=territory.region_name,
        start_year=territory.start_year,
        end_year=territory.end_year,
        geometry=wkb_geom,
        source_notes=territory.source_notes,
        bibliography=territory.bibliography,
        confidence=territory.confidence,
    )

    db.add(db_territory)
    db.commit()
    db.refresh(db_territory)

    return TerritoryResponse(
        id=db_territory.id,
        nation_key=db_territory.nation_key,
        region_name=db_territory.region_name,
        start_year=db_territory.start_year,
        end_year=db_territory.end_year,
        geometry=geometry_service.wkb_to_geojson(db_territory.geometry),
        source_notes=db_territory.source_notes,
        bibliography=db_territory.bibliography,
        confidence=db_territory.confidence,
        created_at=db_territory.created_at,
        updated_at=db_territory.updated_at,
    )


@router.patch("/{territory_id}", response_model=TerritoryResponse)
def update_territory(
    territory_id: int,
    updates: TerritoryUpdate,
    db: Session = Depends(get_db),
):
    """Update a territory."""
    territory = db.query(Territory).filter(Territory.id == territory_id).first()
    if not territory:
        raise HTTPException(status_code=404, detail=f"Territory {territory_id} not found")

    update_data = updates.model_dump(exclude_unset=True)

    # Handle geometry separately
    if "geometry" in update_data:
        geom = update_data.pop("geometry")
        is_valid, error = geometry_service.validate_geojson(geom)
        if not is_valid:
            raise HTTPException(status_code=400, detail=f"Invalid geometry: {error}")
        territory.geometry = geometry_service.geojson_to_wkb(geom)

    for field, value in update_data.items():
        setattr(territory, field, value)

    db.commit()
    db.refresh(territory)

    return TerritoryResponse(
        id=territory.id,
        nation_key=territory.nation_key,
        region_name=territory.region_name,
        start_year=territory.start_year,
        end_year=territory.end_year,
        geometry=geometry_service.wkb_to_geojson(territory.geometry),
        source_notes=territory.source_notes,
        bibliography=territory.bibliography,
        confidence=territory.confidence,
        created_at=territory.created_at,
        updated_at=territory.updated_at,
    )


@router.delete("/{territory_id}", status_code=204)
def delete_territory(territory_id: int, db: Session = Depends(get_db)):
    """Delete a territory."""
    territory = db.query(Territory).filter(Territory.id == territory_id).first()
    if not territory:
        raise HTTPException(status_code=404, detail=f"Territory {territory_id} not found")

    db.delete(territory)
    db.commit()
