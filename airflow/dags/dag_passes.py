"""Hourly: TLEs, radio and visual pass predictions, and the sky track of each pass."""

import os
from datetime import datetime, timedelta, timezone

from airflow.sdk import dag, task

from satpanel import db, n2yo, transform

DAYS = 2  # 48 h horizon, see docs/01_requerimientos.md
MIN_ELEVATION_DEG = 10
MIN_VISIBILITY_S = 60


@dag(
    schedule="5 * * * *",
    start_date=datetime(2026, 12, 1, tzinfo=timezone.utc),
    catchup=False,
    max_active_runs=1,
    default_args={"retries": 2, "retry_delay": timedelta(minutes=2)},
    tags=["n2yo"],
)
def n2yo_passes():
    """Refresh TLEs and pass predictions, then compute the track of each new pass."""
    @task
    def ingest_tle() -> None:
        with db.connect() as conn:
            for norad_id in db.catalog(conn):
                payload = n2yo.tle(norad_id)
                db.insert_tle(conn, transform.tle_row(payload))
                db.log_call(conn, "tle", payload, norad_id)

    @task
    def ingest_passes() -> None:
        with db.connect() as conn:
            for norad_id in db.catalog(conn, "radio"):
                payload = n2yo.radio_passes(norad_id, DAYS, MIN_ELEVATION_DEG)
                db.replace_upcoming_passes(conn, norad_id, "radio", transform.pass_rows(payload, "radio"))
                db.log_call(conn, "radiopasses", payload, norad_id)
            for norad_id in db.catalog(conn, "visual"):
                payload = n2yo.visual_passes(norad_id, DAYS, MIN_VISIBILITY_S)
                db.replace_upcoming_passes(conn, norad_id, "visual", transform.pass_rows(payload, "visual"))
                db.log_call(conn, "visualpasses", payload, norad_id)

    @task
    def compute_tracks() -> None:
        observer = {
            "lat": float(os.environ["OBSERVER_LAT"]),
            "lng": float(os.environ["OBSERVER_LNG"]),
            "alt_m": float(os.environ["OBSERVER_ALT"]),
        }
        with db.connect() as conn:
            tles = db.latest_tles(conn)
            for norad_id, kind, start, end in db.passes_without_track(conn):
                line1, line2 = tles[norad_id]
                points = transform.pass_track(line1, line2, start, end, **observer)
                db.insert_track(conn, norad_id, kind, start, points)

    [ingest_tle(), ingest_passes()] >> compute_tracks()


n2yo_passes()
