"""Minimal client for the N2YO REST API v1.

Reads ``N2YO_API_KEY`` and ``OBSERVER_LAT/LNG/ALT`` from the environment.
"""

import json
import os
import urllib.error
import urllib.request

BASE_URL = "https://api.n2yo.com/rest/v1/satellite"


def _observer() -> str:
    return f"{os.environ['OBSERVER_LAT']}/{os.environ['OBSERVER_LNG']}/{os.environ['OBSERVER_ALT']}"


def fetch(path: str) -> dict:
    """Call an endpoint and return the decoded JSON.

    Args:
        path: Endpoint path after the base URL, e.g. ``tle/25544``.

    Raises:
        RuntimeError: If the request fails or the API returns an error payload.
    """
    # N2YO expects the key appended with '&', not '?'.
    url = f"{BASE_URL}/{path}&apiKey={os.environ['N2YO_API_KEY']}"
    try:
        with urllib.request.urlopen(url, timeout=20) as response:
            data = json.load(response)
    except urllib.error.URLError as exc:
        # The URL is not included: it carries the API key.
        raise RuntimeError(f"{path}: request failed ({exc.reason})") from None
    if "error" in data:
        raise RuntimeError(f"{path}: API error ({data['error']})")
    return data


def tle(norad_id: int) -> dict:
    """Latest two-line element set of one satellite."""
    return fetch(f"tle/{norad_id}")


def positions(norad_id: int, seconds: int) -> dict:
    """Future positions seen from the observer, one per second (max 300)."""
    return fetch(f"positions/{norad_id}/{_observer()}/{seconds}")


def above(radius_deg: int, category: int) -> dict:
    """Objects of a category within ``radius_deg`` of the observer's zenith."""
    return fetch(f"above/{_observer()}/{radius_deg}/{category}")


def radio_passes(norad_id: int, days: int, min_elevation_deg: int) -> dict:
    """Radio passes (start, peak, end) over the next ``days`` above a minimum elevation."""
    return fetch(f"radiopasses/{norad_id}/{_observer()}/{days}/{min_elevation_deg}")


def visual_passes(norad_id: int, days: int, min_visibility_s: int) -> dict:
    """Naked-eye passes over the next ``days`` lasting at least ``min_visibility_s``."""
    return fetch(f"visualpasses/{norad_id}/{_observer()}/{days}/{min_visibility_s}")
