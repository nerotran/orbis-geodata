from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase
from geoalchemy2 import Geometry  # noqa: F401 - registers geometry type

from src.config import get_settings


settings = get_settings()

engine = create_engine(settings.database_url, echo=settings.debug)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    pass


def get_db():
    """Dependency for FastAPI routes."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
