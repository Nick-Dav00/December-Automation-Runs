#!/usr/bin/env bash
# Start the December Automation Tracker Server
cd "$(dirname "$0")"
PORT="${PORT:-8080}"
HOST="${HOST:-0.0.0.0}"

echo "Starting December Automation Run Tracker on http://${HOST}:${PORT} ..."
python3 server.py --host "${HOST}" --port "${PORT}"
