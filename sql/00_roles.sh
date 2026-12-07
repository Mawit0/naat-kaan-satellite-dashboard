#!/bin/bash
# Creates the application roles and the Airflow metadata database.
# Runs once, on the first start of an empty Postgres volume.
set -euo pipefail

psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" \
    -v airflow_pw="$AIRFLOW_DB_PASSWORD" \
    -v dashboard_pw="$DASHBOARD_DB_PASSWORD" <<'SQL'
CREATE ROLE airflow LOGIN PASSWORD :'airflow_pw';
CREATE ROLE dashboard LOGIN PASSWORD :'dashboard_pw';
CREATE DATABASE airflow OWNER airflow;
SQL
