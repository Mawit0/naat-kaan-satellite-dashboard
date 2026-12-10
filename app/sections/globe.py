"""Hero · live globe: where the six studied satellites are right now, seen from the UPY."""

from datetime import datetime, timedelta

import pandas as pd
from shiny import module, reactive, render, ui
from skyfield.api import EarthSatellite, load, wgs84

import config
import db
from sections.now import fmt_wait, load_next_pass

TRAIL_MIN = 15  # past minutes drawn as the bright trail
AHEAD_MIN = 95  # about one LEO orbit ahead, drawn dim
STEP_S = 30  # the browser interpolates between samples, so motion stays smooth
_TS = load.timescale(builtin=True)  # builtin: no network download at startup


def load_tles() -> pd.DataFrame:
    """Latest TLE of every catalog satellite."""
    return db.query(
        """
        SELECT DISTINCT ON (t.norad_id) t.norad_id, s.name, t.line1, t.line2
        FROM tle t JOIN satellites s USING (norad_id)
        ORDER BY t.norad_id, t.fetched_at DESC
        """
    )


def build_tracks(tles: pd.DataFrame, now: datetime) -> list[dict]:
    """Sample each satellite's path around ``now`` and its current elevation from the UPY.

    Returns:
        One dict per satellite: name, first sample time and step (ms), lat/lon/alt_km
        lists and ``el_now`` in degrees (> 0 means above the UPY horizon).
    """
    start = now - timedelta(minutes=TRAIL_MIN)
    n = (TRAIL_MIN + AHEAD_MIN) * 60 // STEP_S + 1
    times = _TS.from_datetimes([start + timedelta(seconds=i * STEP_S) for i in range(n)])
    upy = wgs84.latlon(config.OBSERVER_LAT, config.OBSERVER_LON)
    t_now = _TS.from_datetime(now)
    tracks = []
    for r in tles.itertuples():
        sat = EarthSatellite(r.line1, r.line2, r.name, _TS)
        geo = wgs84.geographic_position_of(sat.at(times))
        el_now = (sat - upy).at(t_now).altaz()[0].degrees
        tracks.append({
            "name": r.name,
            "t0_ms": int(start.timestamp() * 1000),
            "step_ms": STEP_S * 1000,
            "lat": [round(v, 2) for v in geo.latitude.degrees],
            "lon": [round(v, 2) for v in geo.longitude.degrees],
            "alt_km": [round(v) for v in geo.elevation.km],
            "el_now": round(float(el_now), 1),
        })
    return tracks


def build_callout(tracks: list[dict], next_pass: pd.DataFrame) -> ui.Tag:
    """Big number in the corner: the highest satellite over the UPY, or the next pass."""
    above = [t for t in tracks if t["el_now"] > 0]
    if above:
        best = max(above, key=lambda t: t["el_now"])
        return ui.div(
            ui.div(f"{best['name']} · over the UPY now", class_="globe-kicker live"),
            ui.div(f"{best['el_now']:.0f}°", class_="globe-big"),
        )
    if next_pass.empty:
        return ui.div(ui.div("No tracked satellite over the UPY", class_="globe-kicker"))
    row = next_pass.iloc[0]
    return ui.div(
        ui.div(f"Next: {row['name']}", class_="globe-kicker"),
        ui.div(fmt_wait(row["start_ts"]), class_="globe-big"),
    )


@module.ui
def section_ui():
    """Full-bleed globe canvas with the overhead callout."""
    return ui.div(
        ui.div(id="globe", class_="globe-canvas", role="img",
               aria_label="Globe with the UPY and the six tracked satellites in real time"),
        ui.div(ui.output_ui("callout"), class_="globe-callout"),
        class_="globe-hero",
    )


@module.server
def section_server(input, output, session, tick: reactive.Calc_):
    """Render the section's outputs on every refresh ``tick``."""
    @reactive.calc
    def tracks() -> list[dict]:
        return build_tracks(load_tles(), tick())

    @reactive.effect
    async def _push_tracks():
        await session.send_custom_message("globe-tracks", {
            "observer": [config.OBSERVER_LAT, config.OBSERVER_LON],
            "sats": tracks(),
        })

    @render.ui
    def callout():
        tick()
        return build_callout(tracks(), load_next_pass())
