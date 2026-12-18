#!/usr/bin/env bash
# Enable Coolify API, set proxy type, prepare for public GitHub deploy.
set -euo pipefail

docker exec coolify-db psql -U coolify -d coolify -c "UPDATE instance_settings SET is_api_enabled = true WHERE id = 0;"
echo "API enabled: $(docker exec coolify-db psql -U coolify -d coolify -tAc 'SELECT is_api_enabled FROM instance_settings LIMIT 1;')"

# List projects / servers / teams for API wiring
docker exec coolify-db psql -U coolify -d coolify -c "SELECT id, uuid, name FROM projects LIMIT 5;"
docker exec coolify-db psql -U coolify -d coolify -c "SELECT id, uuid, name, ip FROM servers LIMIT 5;"
docker exec coolify-db psql -U coolify -d coolify -c "SELECT id, uuid, name, project_id FROM environments LIMIT 10;"
docker exec coolify-db psql -U coolify -d coolify -c "\d servers" | head -40
docker exec coolify-db psql -U coolify -d coolify -c "SELECT id, uuid, name, proxy_type FROM servers;"