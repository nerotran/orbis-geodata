#!/bin/bash
set -e

echo "Waiting for database..."
while ! pg_isready -h db -p 5432 -U orbis -q; do
    sleep 1
done
echo "Database is ready!"

# Wait for API to finish migrations
echo "Waiting for migrations (5s)..."
sleep 5

echo "Seeding nations..."
python scripts/seed_nations.py

echo "Seed complete!"
