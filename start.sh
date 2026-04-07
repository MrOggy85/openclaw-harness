#!/usr/bin/env bash
set -euo pipefail

IMAGE_NAME="openclaw"
CONTAINER_NAME="openclaw"
APP_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Persistent directories on the host
DATA_DIR="$APP_DIR/data"
HOME_DIR="$APP_DIR/home"

echo "==> Building Docker image '$IMAGE_NAME'..."
docker build -t "$IMAGE_NAME" "$APP_DIR"

echo "==> Stopping and removing existing container (if any)..."
docker stop "$CONTAINER_NAME"
docker rm -f "$CONTAINER_NAME" 2>/dev/null || true

echo "==> Starting container '$CONTAINER_NAME'..."
docker run -d \
    --name "$CONTAINER_NAME" \
    --restart unless-stopped \
    --hostname openclaw \
    -v "$HOME_DIR":/home/openclaw \
    "$IMAGE_NAME"

echo ""
echo "Container '$CONTAINER_NAME' is running."
echo "Enter it with:"
echo "  docker exec -it $CONTAINER_NAME bash"
