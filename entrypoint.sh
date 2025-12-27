#!/usr/bin/env bash
set -e

# load env vars from .env if present (for local dev)
if [ -f .env ]; then
  export $(grep -v '^#' .env | xargs)
fi

# Wait for Postgres if using it
if [ "${DJANGO_DB_ENGINE}" != "sqlite" ]; then
  echo "Waiting for Postgres..."
  if command -v pg_isready >/dev/null 2>&1; then
    until pg_isready -h "${POSTGRES_HOST}" -p "${POSTGRES_PORT}" -U "${POSTGRES_USER}" >/dev/null 2>&1; do
      sleep 1
    done
  else
    # Fallback Python-based wait (requires psycopg2)
    until python - <<PY
import os, sys, time
import psycopg2
try:
    conn = psycopg2.connect(
        dbname=os.environ.get('POSTGRES_DB','urlslice'),
        user=os.environ.get('POSTGRES_USER','postgres'),
        password=os.environ.get('POSTGRES_PASSWORD','postgres'),
        host=os.environ.get('POSTGRES_HOST','db'),
        port=int(os.environ.get('POSTGRES_PORT','5432'))
    )
    conn.close()
    sys.exit(0)
except Exception as e:
    sys.exit(1)
PY
    do
      sleep 1
    done
  fi
fi

# Run migrations
python manage.py migrate --noinput

# Create superuser if env var provided
if [ -n "${DJANGO_SUPERUSER_USERNAME}" ] && [ -n "${DJANGO_SUPERUSER_PASSWORD}" ]; then
  python - <<PY
import os
from django.contrib.auth import get_user_model
User = get_user_model()
username = os.environ.get('DJANGO_SUPERUSER_USERNAME')
email = os.environ.get('DJANGO_SUPERUSER_EMAIL', '')
password = os.environ.get('DJANGO_SUPERUSER_PASSWORD')
if not User.objects.filter(username=username).exists():
    User.objects.create_superuser(username=username, email=email, password=password)
    print("Created superuser:", username)
else:
    print("Superuser already exists:", username)
PY
fi

# Start app with uvicorn
exec uvicorn config.asgi:application --host 0.0.0.0 --port 8000
