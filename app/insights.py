"""Data-driven facts the mascots tell between charts; pure functions so they can be tested."""

import math

import pandas as pd

EARTH_MU_KM3_S2 = 398_600.4418
EARTH_RADIUS_KM = 6_378.137
LIGHT_KM_S = 299_792.458
FIST_DEG = 10  # a closed fist at arm's length covers about 10° of sky


def orbital_speed_km_s(alt_km: float) -> float:
    """Speed of a circular orbit at ``alt_km``."""
    return math.sqrt(EARTH_MU_KM3_S2 / (EARTH_RADIUS_KM + alt_km))


def doppler_max_khz(freq_mhz: float, alt_km: float) -> float:
    """Upper bound of the Doppler shift: the radial speed never exceeds the orbital speed."""
    return freq_mhz * 1_000 * orbital_speed_km_s(alt_km) / LIGHT_KM_S


def fists(elevation_deg: float) -> int:
    """Elevation expressed in fists above the horizon (at least 1)."""
    return max(1, round(elevation_deg / FIST_DEG))


def oldest_overhead(snapshot: pd.DataFrame, today: pd.Timestamp) -> tuple[str, int, int] | None:
    """Name, launch year and age in years of the oldest object currently overhead."""
    dated = snapshot.dropna(subset=["launch_date"])
    if dated.empty:
        return None
    row = dated.loc[pd.to_datetime(dated["launch_date"]).idxmin()]
    launch = pd.Timestamp(row["launch_date"])
    age = today.year - launch.year - ((today.month, today.day) < (launch.month, launch.day))
    return row["name"], launch.year, age


def visibility_share(passes: pd.DataFrame, name: str = "ISS") -> tuple[int, int] | None:
    """How many of a satellite's passes can be seen with the naked eye, out of all of them."""
    sat = passes[passes["name"] == name]
    if sat.empty:
        return None
    return int((sat["kind"] == "visual").sum()), len(sat)


def busiest(passes: pd.DataFrame) -> tuple[str, int] | None:
    """Satellite with the most windows in the horizon."""
    if passes.empty:
        return None
    counts = passes["name"].value_counts()
    return counts.index[0], int(counts.iloc[0])


if __name__ == "__main__":  # self-check: python app/insights.py
    assert round(orbital_speed_km_s(420), 1) == 7.7
    assert round(doppler_max_khz(145.8, 420), 1) == 3.7
    assert fists(82) == 8 and fists(3) == 1
    snap = pd.DataFrame({"name": ["A", "OSCAR 6"], "launch_date": ["2020-01-01", "1972-10-15"]})
    assert oldest_overhead(snap, pd.Timestamp("2026-12-09")) == ("OSCAR 6", 1972, 54)
    p = pd.DataFrame({"name": ["ISS", "ISS", "ISS", "SO-50"], "kind": ["radio", "visual", "radio", "radio"]})
    assert visibility_share(p) == (1, 3) and busiest(p) == ("ISS", 3)
    import sys; sys.path.insert(0, str(__import__("pathlib").Path(__file__).parent))
    from sections.learn import kepler_period_min, max_latitude
    assert round(kepler_period_min(417), 1) == 92.9  # ISS
    assert max_latitude(51.6) == 51.6 and round(max_latitude(97.4), 1) == 82.6
    print("ok")
