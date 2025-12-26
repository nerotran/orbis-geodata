from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional

from src.database import get_db
from src.models import Nation, NationAlias, Territory
from src.api.schemas import (
    NationCreate,
    NationUpdate,
    NationResponse,
    NationTimeline,
    TimelineEntry,
)

router = APIRouter()


@router.get("", response_model=list[NationResponse])
def list_nations(
    region: Optional[str] = Query(None, description="Filter by region"),
    category: Optional[str] = Query(None, description="Filter by category"),
    db: Session = Depends(get_db),
):
    """List all nations with optional filters."""
    query = db.query(Nation)

    if region:
        query = query.filter(Nation.region == region)
    if category:
        query = query.filter(Nation.category == category)

    nations = query.order_by(Nation.display_name).all()

    return [
        NationResponse(
            id=n.id,
            key=n.key,
            display_name=n.display_name,
            color=n.color,
            category=n.category,
            region=n.region,
            founded_year=n.founded_year,
            dissolved_year=n.dissolved_year,
            wiki_url=n.wiki_url,
            metadata=n.metadata_ or {},
            aliases=[a.alias for a in n.aliases],
        )
        for n in nations
    ]


@router.get("/{key}", response_model=NationResponse)
def get_nation(key: str, db: Session = Depends(get_db)):
    """Get a nation by key."""
    nation = db.query(Nation).filter(Nation.key == key).first()

    if not nation:
        # Check aliases
        alias = db.query(NationAlias).filter(NationAlias.alias == key).first()
        if alias:
            nation = db.query(Nation).filter(Nation.key == alias.nation_key).first()

    if not nation:
        raise HTTPException(status_code=404, detail=f"Nation '{key}' not found")

    return NationResponse(
        id=nation.id,
        key=nation.key,
        display_name=nation.display_name,
        color=nation.color,
        category=nation.category,
        region=nation.region,
        founded_year=nation.founded_year,
        dissolved_year=nation.dissolved_year,
        wiki_url=nation.wiki_url,
        metadata=nation.metadata_ or {},
        aliases=[a.alias for a in nation.aliases],
    )


@router.post("", response_model=NationResponse, status_code=201)
def create_nation(nation: NationCreate, db: Session = Depends(get_db)):
    """Create a new nation."""
    # Check if key already exists
    existing = db.query(Nation).filter(Nation.key == nation.key).first()
    if existing:
        raise HTTPException(status_code=409, detail=f"Nation with key '{nation.key}' already exists")

    db_nation = Nation(
        key=nation.key,
        display_name=nation.display_name,
        color=nation.color,
        category=nation.category,
        region=nation.region,
        founded_year=nation.founded_year,
        dissolved_year=nation.dissolved_year,
        wiki_url=nation.wiki_url,
        metadata_=nation.metadata,
    )

    db.add(db_nation)
    db.commit()
    db.refresh(db_nation)

    return NationResponse(
        id=db_nation.id,
        key=db_nation.key,
        display_name=db_nation.display_name,
        color=db_nation.color,
        category=db_nation.category,
        region=db_nation.region,
        founded_year=db_nation.founded_year,
        dissolved_year=db_nation.dissolved_year,
        wiki_url=db_nation.wiki_url,
        metadata=db_nation.metadata_ or {},
        aliases=[],
    )


@router.patch("/{key}", response_model=NationResponse)
def update_nation(key: str, updates: NationUpdate, db: Session = Depends(get_db)):
    """Update a nation."""
    nation = db.query(Nation).filter(Nation.key == key).first()
    if not nation:
        raise HTTPException(status_code=404, detail=f"Nation '{key}' not found")

    update_data = updates.model_dump(exclude_unset=True)
    if "metadata" in update_data:
        update_data["metadata_"] = update_data.pop("metadata")

    for field, value in update_data.items():
        setattr(nation, field, value)

    db.commit()
    db.refresh(nation)

    return NationResponse(
        id=nation.id,
        key=nation.key,
        display_name=nation.display_name,
        color=nation.color,
        category=nation.category,
        region=nation.region,
        founded_year=nation.founded_year,
        dissolved_year=nation.dissolved_year,
        wiki_url=nation.wiki_url,
        metadata=nation.metadata_ or {},
        aliases=[a.alias for a in nation.aliases],
    )


@router.delete("/{key}", status_code=204)
def delete_nation(key: str, db: Session = Depends(get_db)):
    """Delete a nation and all its territories."""
    nation = db.query(Nation).filter(Nation.key == key).first()
    if not nation:
        raise HTTPException(status_code=404, detail=f"Nation '{key}' not found")

    db.delete(nation)
    db.commit()


@router.get("/{key}/timeline", response_model=NationTimeline)
def get_nation_timeline(key: str, db: Session = Depends(get_db)):
    """Get timeline of territorial changes for a nation."""
    nation = db.query(Nation).filter(Nation.key == key).first()
    if not nation:
        raise HTTPException(status_code=404, detail=f"Nation '{key}' not found")

    territories = (
        db.query(Territory)
        .filter(Territory.nation_key == key)
        .order_by(Territory.start_year)
        .all()
    )

    events = []
    for t in territories:
        events.append(TimelineEntry(
            year=t.start_year,
            region_name=t.region_name,
            event="gained",
        ))
        if t.end_year:
            events.append(TimelineEntry(
                year=t.end_year,
                region_name=t.region_name,
                event="lost",
            ))

    # Sort by year
    events.sort(key=lambda e: e.year)

    return NationTimeline(
        nation_key=nation.key,
        display_name=nation.display_name,
        events=events,
    )
