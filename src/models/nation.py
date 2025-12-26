from sqlalchemy import String, Integer, ForeignKey, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import Optional

from src.database import Base


class Nation(Base):
    __tablename__ = "nations"

    id: Mapped[int] = mapped_column(primary_key=True)
    key: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    display_name: Mapped[str] = mapped_column(String(200), nullable=False)
    color: Mapped[str] = mapped_column(String(7), default="#888888")
    category: Mapped[Optional[str]] = mapped_column(String(100))  # empire, kingdom, republic, city-state
    region: Mapped[Optional[str]] = mapped_column(String(100))  # mediterranean, europe, asia
    founded_year: Mapped[Optional[int]] = mapped_column(Integer)
    dissolved_year: Mapped[Optional[int]] = mapped_column(Integer)
    wiki_url: Mapped[Optional[str]] = mapped_column(String(500))
    metadata_: Mapped[dict] = mapped_column("metadata", JSON, default=dict)

    # Relationships
    aliases: Mapped[list["NationAlias"]] = relationship(back_populates="nation", cascade="all, delete-orphan")
    territories: Mapped[list["Territory"]] = relationship(back_populates="nation", cascade="all, delete-orphan")

    def __repr__(self) -> str:
        return f"<Nation(key={self.key}, display_name={self.display_name})>"


class NationAlias(Base):
    __tablename__ = "nation_aliases"

    alias: Mapped[str] = mapped_column(String(200), primary_key=True)
    nation_key: Mapped[str] = mapped_column(String(100), ForeignKey("nations.key"), nullable=False)

    # Relationships
    nation: Mapped["Nation"] = relationship(back_populates="aliases")

    def __repr__(self) -> str:
        return f"<NationAlias(alias={self.alias}, nation_key={self.nation_key})>"


# Avoid circular import
from src.models.territory import Territory  # noqa: E402, F401
