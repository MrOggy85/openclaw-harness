#!/bin/bash
# watchdog.sh - run this on the host as a background service

while true; do
    # Block until openclaw stops/restarts
    docker wait "$CONTAINER_NAME"
    echo "openclaw restarted, restarting sidecar..."
    # Wait for openclaw to be running again
    sleep 2
    docker restart "${CONTAINER_NAME}-sidecar"
done

