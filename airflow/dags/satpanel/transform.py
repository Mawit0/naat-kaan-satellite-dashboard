"""Pure functions that turn raw N2YO payloads into database rows.

Row tuples follow the column order of the matching table in ``sql/01_schema.sql``.
"""

import math
from datetime import date, datetime, timedelta, timezone

from skyfield.api import EarthSatellite, load, wgs84

EARTH_MU_KM3_S2 = 398_600.4418
EARTH_RADIUS_KM = 6_378.137
UNKNOWN_MAGNITUDE = 100_000  # N2YO sentinel for "brightness not available"


def to_utc(unix_ts: int) -> datetime:
    """Convert a Unix timestamp from N2YO to an aware UTC datetime."""
    return datetime.fromtimestamp(unix_ts, tz=timezone.utc)


def orbit_class(alt_km: float) -> str:
    """Classify an altitude into LEO, MEO, GEO (±200 km band) or HEO."""
    if alt_km < 2_000:
        return "LEO"
    if alt_km < 35_586:
        return "MEO"
    if alt_km <= 35_986:
        return "GEO"
    return "HEO"


def position_rows(payload: dict) -> list[tuple]:
    """Rows for ``positions``: (norad_id, ts, azimuth, elevation, sat_alt_km, eclipsed)."""
    norad_id = payload["info"]["satid"]
    return [
        (norad_id, to_utc(p["timestamp"]), p["azimuth"], p["elevation"],
         p["sataltitude"], p["eclipsed"])
        for p in payload.get("positions") or []
    ]


def above_rows(payload: dict, fetched_at: datetime) -> list[tuple]:
    """Rows for ``above_snapshot``: (fetched_at, norad_id, name, launch_date, sat_alt_km, orbit_class)."""
    return [
        (fetched_at, s["satid"], s["satname"],
         date.fromisoformat(s["launchDate"]) if s.get("launchDate") else None,
         s["satalt"], orbit_class(s["satalt"]))
        for s in payload.get("above") or []
    ]


def pass_rows(payload: dict, kind: str) -> list[tuple]:
    """Rows for ``passes`` (without ``fetched_at``).

    Radio passes carry no duration, so it is derived from start/end. Visual
    passes keep the API value because it covers only the visible segment.

    Args:
        payload: Response of ``radiopasses`` or ``visualpasses``.
        kind: ``"radio"`` or ``"visual"``.
    """
    norad_id = payload["info"]["satid"]
    rows = []
    # The "passes" key is absent, not empty, when there are no passes.
    for p in payload.get("passes") or []:
        mag = p.get("mag")
        rows.append((
            norad_id, kind,
            to_utc(p["startUTC"]), to_utc(p["maxUTC"]), to_utc(p["endUTC"]),
            p["startAz"], p["maxAz"], p["endAz"], p["maxEl"],
            None if mag is None or mag >= UNKNOWN_MAGNITUDE else mag,
            p.get("duration") or p["endUTC"] - p["startUTC"],
        ))
    return rows


def tle_row(payload: dict) -> tuple:
    """Row for ``tle`` (without ``fetched_at``) with orbital parameters derived from it.

    Returns:
        (norad_id, line1, line2, inclination_deg, period_min, mean_alt_km)
    """
    line1, line2 = payload["tle"].splitlines()
    model = EarthSatellite(line1, line2).model
    mean_motion_rad_s = model.no_kozai / 60  # sgp4 stores rad/min
    semi_major_axis_km = (EARTH_MU_KM3_S2 / mean_motion_rad_s**2) ** (1 / 3)
    return (
        payload["info"]["satid"], line1, line2,
        math.degrees(model.inclo),
        2 * math.pi / model.no_kozai,
        semi_major_axis_km - EARTH_RADIUS_KM,
    )


def pass_track(
    line1: str, line2: str, start: datetime, end: datetime,
    lat: float, lng: float, alt_m: float, step_s: int = 10,
) -> list[tuple[datetime, float, float]]:
    """Propagate a TLE over a pass and return (ts, azimuth, elevation) every ``step_s`` seconds.

    The end time is always included so the track closes on the horizon.
    """
    ts = load.timescale()
    satellite = EarthSatellite(line1, line2, ts=ts)
    observer = wgs84.latlon(lat, lng, elevation_m=alt_m)
    n_steps = int((end - start).total_seconds() // step_s)
    instants = [start + timedelta(seconds=i * step_s) for i in range(n_steps + 1)]
    if instants[-1] != end:
        instants.append(end)
    elevation, azimuth, _ = (satellite - observer).at(ts.from_datetimes(instants)).altaz()
    return list(zip(instants, azimuth.degrees.tolist(), elevation.degrees.tolist()))
