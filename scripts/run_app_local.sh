#!/bin/bash
# Run the dashboard on the host with auto-reload, against the Postgres container.
# Usage: scripts/run_app_local.sh [port]   (default 8001; the container uses 8000)
set -euo pipefail
cd "$(dirname "$0")/.."
# Read only the one variable needed; sourcing .env would expose unrelated secrets.
password=$(grep -E '^DASHBOARD_DB_PASSWORD=' .env | cut -d= -f2- | tr -d '[:space:]')
export SATPANEL_DSN="postgresql://dashboard:${password}@127.0.0.1:5433/satpanel"
exec uv run shiny run --reload --port "${1:-8001}" app/app.py
