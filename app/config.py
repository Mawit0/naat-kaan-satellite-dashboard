"""Single place for the dashboard's tunable settings: refresh, timezone, palette and fonts."""

from pathlib import Path

REFRESH_S = 60
TIMEZONE = "America/Merida"
PASS_HORIZON_H = 48
OBSERVER_LAT = 21.03  # UPY, Ucú, Yucatán
OBSERVER_LON = -89.75

# "Na'at Ka'an" night palette, validated with the dataviz palette checker (docs/04_diseno.md §3).
COLORS = {
    "bg": "#06080D",
    "surface": "#0E131F",
    "border": "#1E293B",
    "text": "#F1F5F9",
    "text_muted": "#94A3B8",
    "accent": "#10B981",  # "live/now" marker only, never a data series
    "stale": "#F43F5E",
    "radio": "#0EA5E9",
    "visual": "#D97706",
    "shadow": "#64748B",
}
ACTIVITY_LABELS = {"radio": "Radio", "visual": "Photo"}
ACTIVITY_COLORS = {"radio": COLORS["radio"], "visual": COLORS["visual"]}

FONT_TEXT = "'Space Grotesk', system-ui, sans-serif"
FONT_DISPLAY = "Syne, 'Space Grotesk', sans-serif"
FONT_DATA = "'JetBrains Mono', ui-monospace, monospace"


def plotly_layout(**overrides) -> dict:
    """Return the base Plotly layout for the dark theme, shallow-merged with ``overrides``."""
    axis = {
        "gridcolor": COLORS["border"],
        "zerolinecolor": COLORS["border"],
        "linecolor": COLORS["border"],
        "tickfont": {"color": COLORS["text_muted"], "family": FONT_DATA},
    }
    layout = {
        "paper_bgcolor": COLORS["surface"],
        "plot_bgcolor": COLORS["surface"],
        "font": {"family": FONT_TEXT, "color": COLORS["text"], "size": 13},
        "margin": {"l": 48, "r": 16, "t": 40, "b": 40},
        "hoverlabel": {
            "bgcolor": COLORS["bg"],
            "bordercolor": COLORS["border"],
            "font": {"family": FONT_DATA, "color": COLORS["text"]},
        },
        "xaxis": axis,
        "yaxis": axis,
        "legend": {"font": {"color": COLORS["text_muted"]}},
    }
    layout.update(overrides)
    return layout


# Cache-busting token for www/ assets: changes whenever any static file changes.
ASSET_V = str(int(max(p.stat().st_mtime for p in (Path(__file__).parent / "www").rglob("*") if p.is_file())))

# Catalog text is stored in Spanish (airflow seed); the panel shows it in English.
CATALOG_EN = {
    "Activo": "Active",
    "Intermitente: solo opera con luz solar": "Intermittent: only operates in sunlight",
    "FM voz / SSTV": "FM voice / SSTV",
    "FM voz": "FM voice",
    "Transpondedor lineal USB/CW": "Linear transponder USB/CW",
}


def en(text: object) -> object:
    """English label for a catalog value, or the value unchanged."""
    return CATALOG_EN.get(text, text) if isinstance(text, str) else text
