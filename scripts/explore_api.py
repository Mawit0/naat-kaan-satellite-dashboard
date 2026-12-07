"""Query every N2YO endpoint once and save raw JSON samples to data/samples/.

Run with: uv run --env-file .env scripts/explore_api.py
"""

import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

BASE_URL = "https://api.n2yo.com/rest/v1/satellite"
SAMPLES_DIR = Path(__file__).resolve().parent.parent / "data" / "samples"

# Candidate catalog; this run confirms which ones are active and useful.
CANDIDATES = {
    25544: "ISS",
    27607: "SO-50",
    44909: "RS-44",
    43017: "AO-91",
    48274: "CSS (Tianhe)",
    20580: "Hubble",
}
ABOVE_CATEGORIES = {0: "all", 2: "iss", 18: "amateur_radio"}

DAYS = 2  # prediction window, matches the 48 h horizon in the requirements
MIN_VISIBILITY_S = 60
MIN_ELEVATION_DEG = 10
ABOVE_RADIUS_DEG = 90  # whole sky above the horizon


def fetch(path: str, api_key: str) -> dict:
    """Call an N2YO endpoint and return the decoded JSON.

    Args:
        path: Endpoint path after the base URL, e.g. ``tle/25544``.
        api_key: N2YO license key.

    Raises:
        RuntimeError: If the request fails or the API returns an error payload.
    """
    # N2YO expects the key appended with '&', not '?'.
    url = f"{BASE_URL}/{path}&apiKey={api_key}"
    try:
        with urllib.request.urlopen(url, timeout=20) as response:
            data = json.load(response)
    except urllib.error.URLError as exc:
        raise RuntimeError(f"{path}: request failed ({exc})") from exc
    if "error" in data:
        raise RuntimeError(f"{path}: API error ({data['error']})")
    return data


def save(name: str, data: dict) -> None:
    """Write a JSON sample to SAMPLES_DIR."""
    (SAMPLES_DIR / f"{name}.json").write_text(json.dumps(data, indent=2))


def main() -> None:
    """Fetch one sample per endpoint and print a short summary."""
    api_key = os.environ.get("N2YO_API_KEY")
    if not api_key:
        sys.exit("N2YO_API_KEY is not set. Run with: uv run --env-file .env ...")
    lat = os.environ["OBSERVER_LAT"]
    lng = os.environ["OBSERVER_LNG"]
    alt = os.environ["OBSERVER_ALT"]
    observer = f"{lat}/{lng}/{alt}"
    SAMPLES_DIR.mkdir(parents=True, exist_ok=True)

    print(f"{'satellite':<14}{'tle':>5}{'visual':>8}{'radio':>7}")
    for sat_id, name in CANDIDATES.items():
        tle = fetch(f"tle/{sat_id}", api_key)
        visual = fetch(
            f"visualpasses/{sat_id}/{observer}/{DAYS}/{MIN_VISIBILITY_S}", api_key
        )
        radio = fetch(
            f"radiopasses/{sat_id}/{observer}/{DAYS}/{MIN_ELEVATION_DEG}", api_key
        )
        save(f"tle_{sat_id}", tle)
        save(f"visualpasses_{sat_id}", visual)
        save(f"radiopasses_{sat_id}", radio)
        has_tle = "yes" if tle.get("tle") else "no"
        print(
            f"{name:<14}{has_tle:>5}"
            f"{visual['info']['passescount']:>8}{radio['info']['passescount']:>7}"
        )

    positions = fetch(f"positions/25544/{observer}/300", api_key)
    save("positions_25544", positions)
    print(f"\npositions ISS: {len(positions['positions'])} points")

    for cat_id, label in ABOVE_CATEGORIES.items():
        above = fetch(f"above/{observer}/{ABOVE_RADIUS_DEG}/{cat_id}", api_key)
        save(f"above_{label}", above)
        print(f"above {label:<14}{above['info']['satcount']:>4} satellites")

    print(f"\nTransactions in the last hour: {above['info']['transactionscount']}")
    print(f"Samples saved to {SAMPLES_DIR}")


if __name__ == "__main__":
    main()
