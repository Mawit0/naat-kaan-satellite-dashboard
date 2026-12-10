"""Daily: apply the data-retention policy."""

from datetime import datetime, timedelta, timezone

from airflow.sdk import dag, task

from satpanel import db


@dag(
    schedule="0 6 * * *",
    start_date=datetime(2026, 12, 1, tzinfo=timezone.utc),
    catchup=False,
    default_args={"retries": 2, "retry_delay": timedelta(minutes=5)},
    tags=["maintenance"],
)
def satpanel_maintenance():
    """Purge rows past their retention window (see docs/03_arquitectura.md §4)."""
    @task
    def purge_old_rows() -> None:
        with db.connect() as conn:
            db.purge_old_rows(conn)

    purge_old_rows()


satpanel_maintenance()
