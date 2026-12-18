#!/usr/bin/env bash
# Снять учебный стенд с win3. НЕ удаляет системный Caddy и Docker.
set -euo pipefail

echo "Stop homework-flask..."
docker rm -f homework-flask 2>/dev/null || true

if [ -d /data/coolify ]; then
  echo "Stop Coolify stack..."
  if [ -f /data/coolify/source/docker-compose.yml ]; then
    docker compose -f /data/coolify/source/docker-compose.yml down -v --remove-orphans 2>/dev/null || true
  fi
  echo "Remove /data/coolify (Coolify data)..."
  rm -rf /data/coolify
fi

echo "Remove clone and helper files..."
rm -rf /opt/homework-flask /tmp/install_docker.sh

if swapon --show | grep -q swapfile-hw; then
  swapoff /swapfile-hw || true
fi
rm -f /swapfile-hw

echo "Caddy: $(systemctl is-active caddy || true)"
docker ps --format '{{.Names}}' | head -10
echo "Cleanup done."