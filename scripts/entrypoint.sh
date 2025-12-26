#!/bin/bash
set -e

echo "Waiting for database..."
while ! pg_isready -h db -p 5432 -U orbis -q; do
    sleep 1
done
echo "Database is ready!"

echo "Running migrations..."
alembic upgrade head

echo "Starting API..."
exec uvicorn src.main:app --host 0.0.0.0 --port 8000 --reload
