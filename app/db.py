"""Read-only access to the satpanel database (connects with ``SATPANEL_DSN``)."""

import os

import pandas as pd
import psycopg

import config


def query(sql: str, params: tuple | dict | None = None) -> pd.DataFrame:
    """Run a SELECT and return the rows as a DataFrame; timestamps stay tz-aware UTC."""
    with psycopg.connect(os.environ["SATPANEL_DSN"]) as conn:
        cur = conn.execute(sql, params)
        return pd.DataFrame(cur.fetchall(), columns=[c.name for c in cur.description])


def to_local(timestamps: pd.Series) -> pd.Series:
    """Convert UTC timestamps to the observer's local time."""
    return pd.to_datetime(timestamps, utc=True).dt.tz_convert(config.TIMEZONE)
