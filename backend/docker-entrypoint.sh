#!/bin/sh
set -eu

echo "Running Alembic migrations..."
alembic upgrade head

echo "Bootstrapping reference data..."
python scripts/bootstrap_reference_data.py

if [ -n "${BOOTSTRAP_ADMIN_EMAIL:-}" ] && [ -n "${BOOTSTRAP_ADMIN_USERNAME:-}" ] && [ -n "${BOOTSTRAP_ADMIN_PASSWORD:-}" ]; then
  echo "Ensuring bootstrap admin user for ${BOOTSTRAP_ADMIN_EMAIL}..."
  python scripts/create_admin.py \
    --email "${BOOTSTRAP_ADMIN_EMAIL}" \
    --username "${BOOTSTRAP_ADMIN_USERNAME}" \
    --password "${BOOTSTRAP_ADMIN_PASSWORD}" \
    --full-name "${BOOTSTRAP_ADMIN_FULL_NAME:-Local Demo User}" \
    --user-role "${BOOTSTRAP_ADMIN_USER_ROLE:-doctor}"
else
  echo "Skipping bootstrap admin user: BOOTSTRAP_ADMIN_EMAIL/USERNAME/PASSWORD not fully set"
fi

echo "Starting application..."
exec "$@"
