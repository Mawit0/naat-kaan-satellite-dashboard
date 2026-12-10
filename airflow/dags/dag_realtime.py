"""Every minute: positions of the study catalog and amateur-radio objects overhead."""

from datetime import datetime, timedelta, timezone

from airflow.sdk import dag, task

from satpanel import db, n2yo, transform

POSITION_WINDOW_S = 60  # exactly one DAG cycle
ABOVE_RADIUS_DEG = 90  # whole sky above the horizon
AMATEUR_RADIO_CATEGORY = 18


@dag(
    schedule="* * * * *",
    start_date=datetime(2026, 12, 1, tzinfo=timezone.utc),
    catchup=False,
    max_active_runs=1,
    dagrun_timeout=timedelta(seconds=55),
    default_args={"retries": 1, "retry_delay": timedelta(seconds=10)},
    tags=["n2yo"],
)
def n2yo_realtime():
    """Ingest catalog positions and the amateur-radio objects overhead, in parallel."""
    @task(execution_timeout=timedelta(seconds=40))
    def ingest_positions() -> None:
        with db.connect() as conn:
            for norad_id in db.catalog(conn):
                payload = n2yo.positions(norad_id, POSITION_WINDOW_S)
                db.insert_positions(conn, transform.position_rows(payload))
                db.log_call(conn, "positions", payload, norad_id)

    @task(execution_timeout=timedelta(seconds=40))
    def ingest_above() -> None:
        fetched_at = datetime.now(timezone.utc)
        payload = n2yo.above(ABOVE_RADIUS_DEG, AMATEUR_RADIO_CATEGORY)
        with db.connect() as conn:
            db.insert_above(conn, transform.above_rows(payload, fetched_at))
            db.log_call(conn, "above", payload)

    ingest_positions()
    ingest_above()


n2yo_realtime()
