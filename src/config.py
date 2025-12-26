from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    database_url: str = "postgresql://orbis:orbis_dev@localhost:5433/orbis"
    debug: bool = True

    # API settings
    api_title: str = "Orbis Geodata API"
    api_description: str = "Historical territory data API for Terra and other consumers"
    api_version: str = "0.1.0"

    class Config:
        env_file = ".env"


@lru_cache
def get_settings() -> Settings:
    return Settings()
