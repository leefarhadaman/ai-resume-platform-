#!/usr/bin/env bash
# Run Alembic migrations in production via Docker Compose.
# Usage: ./scripts/migrate_prod.sh [--dry-run]

set -euo pipefail

COMPOSE_FILE="docker-compose.prod.yml"
ENV_FILE=".env.prod"
DRY_RUN=false

for arg in "$@"; do
  case $arg in
    --dry-run) DRY_RUN=true ;;
  esac
done

echo "=== Production Migration Script ==="
echo "Compose file : $COMPOSE_FILE"
echo "Env file     : $ENV_FILE"
echo "Dry run      : $DRY_RUN"
echo ""

if [ ! -f "$ENV_FILE" ]; then
  echo "ERROR: $ENV_FILE not found. Copy .env.example to .env.prod and configure it."
  exit 1
fi

if [ "$DRY_RUN" = true ]; then
  echo "[DRY RUN] Would run: alembic upgrade head"
  echo "[DRY RUN] Current migration status:"
  docker compose -f "$COMPOSE_FILE" --env-file "$ENV_FILE" \
    exec backend alembic current
  exit 0
fi

echo "Running migrations..."
docker compose -f "$COMPOSE_FILE" --env-file "$ENV_FILE" \
  exec backend alembic upgrade head

echo ""
echo "Migration complete. Current revision:"
docker compose -f "$COMPOSE_FILE" --env-file "$ENV_FILE" \
  exec backend alembic current

echo ""
echo "Done."
