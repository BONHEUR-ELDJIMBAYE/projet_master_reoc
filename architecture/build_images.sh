#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"

docker build -t zone:latest \
  -f "$PROJECT_DIR/zone/zone.Dockerfile" \
  "$PROJECT_DIR/zone"

docker build -t gi:latest \
  -f "$PROJECT_DIR/gi/gi.Dockerfile" \
  "$PROJECT_DIR/gi"

docker build -t zone-client:latest \
  -f "$PROJECT_DIR/zone_client/zone_client.Dockerfile" \
  "$PROJECT_DIR/zone_client"