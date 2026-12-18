#!/usr/bin/env bash
set -euo pipefail
docker exec coolify-db psql -U coolify -d coolify -tAc "SELECT tablename FROM pg_tables WHERE schemaname='public' ORDER BY 1;" | grep -i setting
docker exec coolify-db psql -U coolify -d coolify -c "\d instance_settings" 2>/dev/null || true
docker exec coolify-db psql -U coolify -d coolify -c "SELECT * FROM instance_settings LIMIT 20;" 2>/dev/null || true
docker exec coolify-db psql -U coolify -d coolify -c "SELECT id,tokenable_type,left(name,20) n FROM personal_access_tokens LIMIT 5;"