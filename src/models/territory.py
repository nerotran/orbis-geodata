from sqlalchemy import String, Integer, Float, Text, ForeignKey, ARRAY, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from geoalchemy2 import Geometry
from datetime import datetime
from typing import Optional, TYPE_CHECKING

from src.database import Base

if TYPE_CHECKING:
    from src.models.nation import Nation


class Territory(Base):
    __tablename__ = "territories"

    id: Mapped[int] = mapped_column(primary_key=True)
    nation_key: Mapped[str] = mapped_column(String(100), ForeignKey("nations.key"), nullable=False)
    region_name: Mapped[Optional[str]] = mapped_column(String(200))  # Sicily, Hispania, Mesopotamia
    start_year: Mapped[int] = mapped_column(Integer, nullable=False)  # when gained (negative for BC)
    end_year: Mapped[Optional[int]] = mapped_column(Integer)  # when lost (NULL = still held)
    geometry: Mapped[bytes] = mapped_column(Geometry("MULTIPOLYGON", srid=4326))

    # Provenance (all original research)
    source_notes: Mapped[Optional[str]] = mapped_column(Text)
    bibliography: Mapped[Optional[list[str]]] = mapped_column(ARRAY(Text))
    confidence: Mapped[float] = mapped_column(Float, default=1.0)  # 1.0 = solid, lower = uncertain

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(default=func.now())
    updated_at: Mapped[datetime] = mapped_column(default=func.now(), onupdate=func.now())

    # Relationships
    nation: Mapped["Nation"] = relationship(back_populates="territories")

    def __repr__(self) -> str:
        return f"<Territory(id={self.id}, nation_key={self.nation_key}, region_name={self.region_name})>"
