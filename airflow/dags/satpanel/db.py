"""PostgreSQL access for the ingestion pipeline.

Connects with the ``SATPANEL_DSN`` environment variable. Callers own the
transaction: use ``with connect() as conn:`` so every write commits or rolls back together.
"""

import os
from datetime import datetime, timezone

import psycopg

RETENTION_SQL = (
    "DELETE FROM positions WHERE ts < now() - interval '24 hours'",
    "DELETE FROM above_snapshot WHERE fetched_at < now() - interval '24 hours'",
    "DELETE FROM passes WHERE end_ts < now() - interval '1 day'",
    "DELETE FROM api_log WHERE called_at < now() - interval '7 days'",
    """DELETE FROM tle t WHERE fetched_at < (
           SELECT max(fetched_at) FROM tle WHERE norad_id = t.norad_id)""",
)


def connect() -> psycopg.Connection:
    """Open a connection to the satpanel database."""
    return psycopg.connect(os.environ["SATPANEL_DSN"])


def catalog(conn: psycopg.Connection, activity: str | None = None) -> list[int]:
    """Return the NORAD ids of the study catalog, optionally filtered by activity."""
    if activity is None:
        rows = conn.execute("SELECT norad_id FROM satellites ORDER BY norad_id")
    else:
        rows = conn.execute(
            "SELECT norad_id FROM satellites WHERE %s = ANY(activities) ORDER BY norad_id",
            (activity,),
        )
    return [r[0] for r in rows]


def log_call(conn: psycopg.Connection, endpoint: str, payload: dict, norad_id: int | None = None) -> None:
    """Record one API call and its ``transactionscount`` in ``api_log``."""
    conn.execute(
        "INSERT INTO api_log (endpoint, norad_id, transactions_count) VALUES (%s, %s, %s)",
        (endpoint, norad_id, payload["info"]["transactionscount"]),
    )


def insert_positions(conn: psycopg.Connection, rows: list[tuple]) -> None:
    """Insert position rows; rows already stored are skipped."""
    with conn.cursor() as cur:
        cur.executemany(
            "INSERT INTO positions VALUES (%s, %s, %s, %s, %s, %s) ON CONFLICT DO NOTHING", rows
        )


def insert_above(conn: psycopg.Connection, rows: list[tuple]) -> None:
    """Insert one ``above`` snapshot; rows already stored are skipped."""
    with conn.cursor() as cur:
        cur.executemany(
            "INSERT INTO above_snapshot VALUES (%s, %s, %s, %s, %s, %s) ON CONFLICT DO NOTHING", rows
        )


def replace_upcoming_passes(conn: psycopg.Connection, norad_id: int, kind: str, rows: list[tuple]) -> None:
    """Replace the not-yet-started passes of one satellite and kind.

    N2YO may shift a predicted start time by a few seconds between calls, so an
    upsert keyed on ``start_ts`` would duplicate passes. Passes already in
    progress are kept untouched so they do not vanish from the panel mid-pass.
    """
    conn.execute(
        "DELETE FROM passes WHERE norad_id = %s AND kind = %s AND start_ts > now()",
        (norad_id, kind),
    )
    now = datetime.now(timezone.utc)
    with conn.cursor() as cur:
        cur.executemany(
            """INSERT INTO passes (norad_id, kind, start_ts, max_ts, end_ts, start_az,
                                   max_az, end_az, max_el, mag, duration_s)
               VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
               ON CONFLICT DO NOTHING""",
            [row for row in rows if row[2] > now],
        )


def insert_tle(conn: psycopg.Connection, row: tuple) -> None:
    """Store a TLE with its derived orbital parameters."""
    conn.execute(
        """INSERT INTO tle (norad_id, line1, line2, inclination_deg, period_min, mean_alt_km)
           VALUES (%s, %s, %s, %s, %s, %s)""",
        row,
    )


def latest_tles(conn: psycopg.Connection) -> dict[int, tuple[str, str]]:
    """Return ``{norad_id: (line1, line2)}`` with the newest TLE of each satellite."""
    rows = conn.execute(
        """SELECT DISTINCT ON (norad_id) norad_id, line1, line2
           FROM tle ORDER BY norad_id, fetched_at DESC"""
    )
    return {norad_id: (line1, line2) for norad_id, line1, line2 in rows}


def passes_without_track(conn: psycopg.Connection) -> list[tuple[int, str, datetime, datetime]]:
    """Return (norad_id, kind, start_ts, end_ts) of unfinished passes lacking a track."""
    return conn.execute(
        """SELECT p.norad_id, p.kind, p.start_ts, p.end_ts FROM passes p
           WHERE p.end_ts > now() AND NOT EXISTS (
               SELECT 1 FROM pass_track t
               WHERE (t.norad_id, t.kind, t.start_ts) = (p.norad_id, p.kind, p.start_ts))"""
    ).fetchall()


def insert_track(
    conn: psycopg.Connection, norad_id: int, kind: str, start_ts: datetime,
    points: list[tuple[datetime, float, float]],
) -> None:
    """Insert the 10 s sky track of one pass."""
    with conn.cursor() as cur:
        cur.executemany(
            "INSERT INTO pass_track VALUES (%s, %s, %s, %s, %s, %s) ON CONFLICT DO NOTHING",
            [(norad_id, kind, start_ts, *point) for point in points],
        )


def purge_old_rows(conn: psycopg.Connection) -> None:
    """Apply the retention policy documented in docs/03_arquitectura.md."""
    for statement in RETENTION_SQL:
        conn.execute(statement)
