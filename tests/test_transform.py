"""Tests for satpanel.transform using real N2YO samples captured on 2026-12-07."""

from datetime import datetime, timezone

import pytest

from satpanel import transform

ISS_TLE = {
    "info": {"satid": 25544},
    "tle": (
        "1 25544U 98067A   26341.51979167  .00009811  00000-0  18101-3 0  9994\r\n"
        "2 25544  51.6299 162.2627 0007266 104.5242 255.6553 15.49771171598623"
    ),
}
ISS_RADIO_PASS = {
    "startAz": 319.48, "startUTC": 1796681985,
    "maxAz": 223.56, "maxEl": 82.76, "maxUTC": 1796682305,
    "endAz": 142.88, "endUTC": 1796682620,
}
UPY = {"lat": 21.03, "lng": -89.75, "alt_m": 10}


@pytest.mark.parametrize("alt_km, expected", [
    (420, "LEO"), (1_999, "LEO"), (2_000, "MEO"), (20_200, "MEO"),
    (35_786, "GEO"), (35_986, "GEO"), (35_987, "HEO"),
])
def test_orbit_class(alt_km, expected):
    assert transform.orbit_class(alt_km) == expected


def test_pass_rows_without_passes_key():
    payload = {"info": {"satid": 44909, "passescount": 0}}
    assert transform.pass_rows(payload, "visual") == []


def test_radio_pass_duration_is_derived():
    payload = {"info": {"satid": 25544}, "passes": [ISS_RADIO_PASS]}
    (row,) = transform.pass_rows(payload, "radio")
    assert row[9] is None  # no magnitude for radio passes
    assert row[10] == 1796682620 - 1796681985


def test_visual_pass_keeps_api_duration_and_drops_unknown_magnitude():
    visual = {**ISS_RADIO_PASS, "mag": 100000, "duration": 240}
    (row,) = transform.pass_rows({"info": {"satid": 25544}, "passes": [visual]}, "visual")
    assert row[9] is None
    assert row[10] == 240


def test_above_rows_accepts_missing_launch_date():
    payload = {"above": [{"satid": 1, "satname": "X", "launchDate": "", "satalt": 800.0}]}
    fetched_at = datetime(2026, 12, 7, tzinfo=timezone.utc)
    assert transform.above_rows(payload, fetched_at) == [(fetched_at, 1, "X", None, 800.0, "LEO")]


def test_tle_row_matches_known_iss_orbit():
    _, line1, line2, inclination, period, altitude = transform.tle_row(ISS_TLE)
    assert line1.startswith("1 25544") and line2.startswith("2 25544")
    assert inclination == pytest.approx(51.63, abs=0.01)
    assert period == pytest.approx(1440 / 15.4977, abs=0.05)
    assert 400 < altitude < 440


def test_pass_track_agrees_with_n2yo_prediction():
    start = transform.to_utc(ISS_RADIO_PASS["startUTC"])
    end = transform.to_utc(ISS_RADIO_PASS["endUTC"])
    _, line1, line2, *_ = transform.tle_row(ISS_TLE)

    track = transform.pass_track(line1, line2, start, end, **UPY)

    assert track[0][0] == start and track[-1][0] == end
    peak = max(elevation for _, _, elevation in track)
    assert peak == pytest.approx(ISS_RADIO_PASS["maxEl"], abs=1.5)
    assert track[0][1] == pytest.approx(ISS_RADIO_PASS["startAz"], abs=2)
    assert track[-1][1] == pytest.approx(ISS_RADIO_PASS["endAz"], abs=2)
