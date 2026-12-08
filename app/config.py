"""Single place for the dashboard's tunable settings: refresh, timezone, palette and fonts."""

REFRESH_S = 60
TIMEZONE = "America/Merida"
PASS_HORIZON_H = 48

# Dark theme validated with the dataviz palette checker (docs/04_diseno.md §3).
COLORS = {
    "bg": "#0B0D12",
    "surface": "#141821",
    "border": "#232937",
    "text": "#E6E8EE",
    "text_muted": "#9AA1B2",
    "accent": "#E5484D",  # UI accent only, never a data series
    "radio": "#2FA3B0",
    "visual": "#D68A1E",
    "shadow": "#7A8194",
}
ACTIVITY_LABELS = {"radio": "Radio", "visual": "Foto"}
ACTIVITY_COLORS = {"radio": COLORS["radio"], "visual": COLORS["visual"]}

FONT_TEXT = "Inter, system-ui, sans-serif"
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
