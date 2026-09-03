#!/bin/bash
set -e

echo "Running database migrations..."
alembic upgrade head

echo "Seeding opportunity data..."
python -m app.utils.seed_data

echo "Seeding real opportunities..."
python -m app.utils.seed_real_data

echo "Seeding admin user..."
if [ -n "$ADMIN_PASSWORD" ]; then
    python -m app.utils.seed_admin
else
    echo "ADMIN_PASSWORD not set, skipping admin seed"
fi

echo "Starting server..."
exec uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}
