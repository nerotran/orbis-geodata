from pydantic import BaseModel, Field
from typing import Optional, Any
from datetime import datetime


# --- Nation Schemas ---

class NationBase(BaseModel):
    key: str = Field(..., min_length=1, max_length=100)
    display_name: str = Field(..., min_length=1, max_length=200)
    color: str = Field(default="#888888", pattern=r"^#[0-9A-Fa-f]{6}$")
    category: Optional[str] = None
    region: Optional[str] = None
    founded_year: Optional[int] = None
    dissolved_year: Optional[int] = None
    wiki_url: Optional[str] = None
    metadata: dict = Field(default_factory=dict)


class NationCreate(NationBase):
    pass


class NationUpdate(BaseModel):
    display_name: Optional[str] = None
    color: Optional[str] = Field(default=None, pattern=r"^#[0-9A-Fa-f]{6}$")
    category: Optional[str] = None
    region: Optional[str] = None
    founded_year: Optional[int] = None
    dissolved_year: Optional[int] = None
    wiki_url: Optional[str] = None
    metadata: Optional[dict] = None


class NationResponse(NationBase):
    id: int
    aliases: list[str] = []

    class Config:
        from_attributes = True


# --- Territory Schemas ---

class TerritoryBase(BaseModel):
    nation_key: str = Field(..., min_length=1, max_length=100)
    region_name: Optional[str] = None
    start_year: int
    end_year: Optional[int] = None
    source_notes: Optional[str] = None
    bibliography: Optional[list[str]] = None
    confidence: float = Field(default=1.0, ge=0.0, le=1.0)


class TerritoryCreate(TerritoryBase):
    geometry: dict  # GeoJSON geometry


class TerritoryUpdate(BaseModel):
    region_name: Optional[str] = None
    start_year: Optional[int] = None
    end_year: Optional[int] = None
    geometry: Optional[dict] = None
    source_notes: Optional[str] = None
    bibliography: Optional[list[str]] = None
    confidence: Optional[float] = Field(default=None, ge=0.0, le=1.0)


class TerritoryResponse(TerritoryBase):
    id: int
    geometry: dict  # GeoJSON geometry
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class TerritoryListResponse(BaseModel):
    """Territory without geometry for list endpoints."""
    id: int
    nation_key: str
    region_name: Optional[str]
    start_year: int
    end_year: Optional[int]
    confidence: float
    created_at: datetime

    class Config:
        from_attributes = True


# --- Timeline Schemas ---

class TimelineEntry(BaseModel):
    year: int
    region_name: Optional[str]
    event: str  # "gained" or "lost"


class NationTimeline(BaseModel):
    nation_key: str
    display_name: str
    events: list[TimelineEntry]


# --- Stats Schemas ---

class StatsResponse(BaseModel):
    total_nations: int
    total_territories: int
    year_range: Optional[tuple[int, int]]
    nations: list[dict[str, Any]]
