# Orbis Geodata

A REST API for historical territory data. Stores and serves territorial boundaries with full provenance tracking for the [Terra](https://github.com/nerotran/terra) project and other consumers.

## Features

- **Temporal queries** — Query territories at any point in history
- **Provenance tracking** — Bibliography, source notes, confidence levels for each territory
- **GeoJSON export** — Export territories for map visualization
- **PostGIS backend** — Spatial queries and geometry validation

## Quick Start

```bash
# Start database and API
docker-compose up

# First-time setup with seed data
docker-compose --profile seed up --build

# API available at http://localhost:8000
# Docs at http://localhost:8000/docs
```

## API Endpoints

### Nations

```
GET  /api/nations                    # List all nations
GET  /api/nations/{key}              # Get nation by key
GET  /api/nations/{key}/timeline     # Get territorial changes
POST /api/nations                    # Create nation
```

### Territories

```
GET  /api/territories                # List territories
GET  /api/territories?year=-50       # Territories at 50 BC
GET  /api/territories?nation=rome    # Filter by nation
GET  /api/territories/{id}           # Get with geometry
POST /api/territories                # Create territory
```

### Export

```
GET  /api/export/geojson?year=-50              # GeoJSON at year
GET  /api/export/geojson?year=-50&union=true   # Union per nation
GET  /api/export/full                          # Full database export
```

## Data Model

### Year Convention

All years are signed integers:
- **BC years are negative:** 500 BC → `-500`
- **AD years are positive:** 117 AD → `117`

### Tables

- **nations** — Civilization metadata (key, display_name, color, category)
- **nation_aliases** — Alternative names for lookup
- **territories** — Boundaries with `start_year`/`end_year` ranges

## Importing Data

### From QGIS

1. Draw boundaries in QGIS
2. Export as GeoJSON
3. Import via script:

```bash
python scripts/import_geojson.py \
  --file sicily.geojson \
  --nation rome \
  --region "Sicily" \
  --start-year -241 \
  --bibliography "Polybius 1.62" "Barrington Atlas Map 33"
```

### Via API

```bash
curl -X POST http://localhost:8000/api/territories \
  -H "Content-Type: application/json" \
  -d '{
    "nation_key": "rome",
    "region_name": "Sicily",
    "start_year": -241,
    "geometry": { "type": "MultiPolygon", "coordinates": [...] },
    "bibliography": ["Polybius 1.62"],
    "source_notes": "Ceded by Carthage after First Punic War"
  }'
```

## Development

### Prerequisites

- Docker and Docker Compose
- Python 3.12+ (for local development)

### Local Setup

```bash
# Start database only
docker-compose up -d db

# Install dependencies
pip install -r requirements.txt

# Run migrations
alembic upgrade head

# Start API with hot reload
uvicorn src.main:app --reload
```

### Testing

```bash
pytest                    # All tests
pytest -v tests/test_api/ # API tests only
```

### Database

- **Host:** localhost
- **Port:** 5433
- **Database:** orbis
- **User:** orbis
- **Password:** orbis_dev

## Tech Stack

- **Framework:** FastAPI
- **Database:** PostgreSQL 16 + PostGIS 3.4
- **ORM:** SQLAlchemy + GeoAlchemy2
- **Migrations:** Alembic
- **GIS:** Shapely, GeoPandas

## License

MIT
