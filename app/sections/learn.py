"""Section 4 · Learn (#aprende): why satellites pass when they do."""

import math

import pandas as pd
import plotly.graph_objects as go
from shiny import module, reactive, render, ui
from shinywidgets import output_widget, render_plotly

import config
import db
import insights
from sections import fact, readouts, section

UPY_LAT = 21.03


GLOSSARY = [
    ("TLE", "Two lines of text with a satellite's orbital parameters; they tell where it is at any moment."),
    ("Azimuth", "Direction along the horizon where the satellite appears: 0° is north, 90° east, 180° south, 270° west."),
    ("Elevation", "Height above the horizon: 0° is right on the horizon and 90° is straight overhead."),
    ("Magnitude", "Apparent brightness. The lower (or more negative), the brighter it looks."),
    ("Eclipse", "When the satellite enters Earth's shadow: no more sunlight, so it can't be seen by eye."),
    ("LEO / MEO / GEO", "Low orbit (up to ~2,000 km), medium (~2,000 to ~35,786 km) and geostationary (~35,786 km, the satellite seems to stand still)."),
]


def load_orbits() -> pd.DataFrame:
    """Return the latest TLE-derived orbit parameters per satellite, sorted by altitude."""
    return db.query(
        """
        SELECT s.name, t.inclination_deg, t.period_min, t.mean_alt_km
        FROM (SELECT DISTINCT ON (norad_id) norad_id, inclination_deg, period_min, mean_alt_km
              FROM tle ORDER BY norad_id, fetched_at DESC) t
        JOIN satellites s USING (norad_id)
        ORDER BY t.mean_alt_km
        """
    )


def kepler_period_min(alt_km: float) -> float:
    """Circular-orbit period from Kepler's third law: T = 2π·sqrt(a³/μ)."""
    a = insights.EARTH_RADIUS_KM + alt_km
    return 2 * math.pi * math.sqrt(a ** 3 / insights.EARTH_MU_KM3_S2) / 60


def max_latitude(inclination_deg: float) -> float:
    """Highest latitude a ground track reaches (retrograde orbits mirror past 90°)."""
    return inclination_deg if inclination_deg <= 90 else 180 - inclination_deg


def build_kepler_figure(df: pd.DataFrame) -> go.Figure:
    """Altitude vs period: the studied satellites sitting on Kepler's curve."""
    hi = max(1500.0, float(df["mean_alt_km"].max()) * 1.1) if len(df) else 1500.0
    h = [300 + k * (hi - 300) / 60 for k in range(61)]
    fig = go.Figure(go.Scatter(
        x=h, y=[kepler_period_min(v) for v in h], mode="lines", name="Kepler's law",
        line={"color": config.COLORS["visual"], "width": 2.5, "dash": "dot"}, hoverinfo="skip"))
    if len(df):
        d = df.sort_values("mean_alt_km")
        fig.add_trace(go.Scatter(
            x=d["mean_alt_km"], y=d["period_min"], mode="markers+text", text=d["name"],
            # Low satellites crowd together: alternate label sides so they stay readable.
            textposition=["bottom right" if i % 2 else "top left" for i in range(len(d))], textfont={"family": config.FONT_DATA, "color": config.COLORS["text"], "size": 12},
            marker={"size": 13, "color": config.COLORS["radio"], "line": {"color": config.COLORS["text"], "width": 1}},
            hovertemplate="<b>%{text}</b><br>%{x:,.0f} km · %{y:.1f} min per orbit<extra></extra>"))
    layout = config.plotly_layout(height=420, showlegend=False, margin={"l": 60, "r": 24, "t": 16, "b": 50})
    layout["xaxis"] = {**layout["xaxis"], "title": "Mean altitude (km)", "range": [120, hi]}
    layout["yaxis"] = {**layout["yaxis"], "title": "Period (min per orbit)"}
    fig.update_layout(**layout)
    fig.add_annotation(x=hi * .62, y=kepler_period_min(hi * .62), text="T² ∝ a³", showarrow=False, yshift=-16, xshift=24,
                       font={"color": config.COLORS["visual"], "family": config.FONT_DATA, "size": 13})
    return fig


def build_latitude_figure(df: pd.DataFrame) -> go.Figure:
    """Latitude band each satellite can fly over (±max latitude), against the UPY at 21° N."""
    d = df.assign(lat=df["inclination_deg"].map(max_latitude)).sort_values("lat")
    reach = d["lat"] >= UPY_LAT
    fig = go.Figure(go.Bar(
        y=d["name"], x=2 * d["lat"], base=-d["lat"], orientation="h",
        marker_color=[config.COLORS["radio"] if r else "#334155" for r in reach],
        customdata=d[["lat", "inclination_deg"]],
        hovertemplate="<b>%{y}</b><br>Flies over %{customdata[0]:.0f}° S to %{customdata[0]:.0f}° N"
                      "<br>Inclination %{customdata[1]:.1f}°<extra></extra>"))
    fig.add_vline(x=UPY_LAT, line_dash="dash", line_color=config.COLORS["visual"], line_width=2.5)
    fig.add_vline(x=0, line_color=config.COLORS["border"])
    fig.add_annotation(x=UPY_LAT, y=1, yref="paper", yanchor="bottom", xanchor="left", showarrow=False,
                       text="UPY 21° N", font={"color": config.COLORS["visual"], "family": config.FONT_DATA, "size": 11})
    layout = config.plotly_layout(height=420, showlegend=False, margin={"l": 78, "r": 24, "t": 28, "b": 50})
    layout["xaxis"] = {**layout["xaxis"], "range": [-90, 90], "tickvals": [-90, -45, 0, 45, 90],
                       "ticktext": ["90° S", "45° S", "equator", "45° N", "90° N"], "title": "Latitude it flies over"}
    layout["yaxis"] = {**layout["yaxis"], "showgrid": False,
                       "tickfont": {"color": config.COLORS["text"], "family": config.FONT_TEXT}}
    fig.update_layout(**layout)
    return fig


def build_headline(df: pd.DataFrame) -> str:
    """Lu'um's takeaway: the ISS numbers and why inclination decides who visits the UPY."""
    iss = df[df["name"] == "ISS"]
    if df.empty or iss.empty:
        return "Higher means slower and longer in view. Our satellites prove it."
    r = iss.iloc[0]
    low_incl = df.loc[df["inclination_deg"].idxmin()]
    return (f"The ISS flies at {r['mean_alt_km']:,.0f} km and circles the Earth every {r['period_min']:.0f} min. "
            f"Its inclination ({r['inclination_deg']:.1f}°) exceeds our latitude ({UPY_LAT:.0f}°), so it crosses "
            f"over the UPY several times a day; {low_incl['name']} ({low_incl['inclination_deg']:.1f}°) barely reaches us.")


def build_explanation(df: pd.DataFrame) -> ui.Tag:
    """Build the explanatory text; every figure comes from ``df``."""
    if df.empty:
        return ui.p("No orbital data yet; check back in a few minutes.", class_="muted")
    low, high = df.loc[df["mean_alt_km"].idxmin()], df.loc[df["mean_alt_km"].idxmax()]
    near = df.loc[(df["inclination_deg"] - UPY_LAT).abs().idxmin()]
    polar = df[df["inclination_deg"] > 90].sort_values("inclination_deg")

    kepler = (
        f"The higher a satellite flies, the slower it moves and the longer its path: "
        f"that is Kepler's third law. {low['name']}, at {low['mean_alt_km']:,.0f} km, "
        f"circles the Earth in {low['period_min']:,.1f} minutes; "
        f"{high['name']}, at {high['mean_alt_km']:,.0f} km, takes {high['period_min']:,.1f}."
    )
    incl = (
        f"Inclination is the angle between the orbit and the equator, and it sets the highest latitude "
        f"the satellite flies over. Ucú sits at {UPY_LAT:.0f}° N, so {near['name']} "
        f"(inclination {near['inclination_deg']:.1f}°) spends the most time near our latitude: "
        f"its northern turns \"slow down\" right around here, so it visits often."
    )
    if len(polar):
        names = ", ".join(f"{r['name']}, {r['inclination_deg']:.1f}°" for _, r in polar.iterrows())
        incl += (f" Above 90° the orbit is polar or sun-synchronous ({names}): "
                 "it crosses near the poles and, as the Earth turns, ends up covering the whole planet.")
    passes = (
        f"A higher satellite sees a larger patch of Earth, like looking out from a higher floor: "
        f"it shows up earlier over the horizon and takes longer to set. That is why "
        f"{high['name']} ({high['mean_alt_km']:,.0f} km) makes longer passes than "
        f"{low['name']} ({low['mean_alt_km']:,.0f} km)."
    )
    return ui.div(
        ui.h3("Altitude and period"), ui.p(kepler),
        ui.h3("Inclination and latitude"), ui.p(incl),
        ui.h3("Height and pass length"), ui.p(passes),
    )


def build_facts(df: pd.DataFrame) -> ui.Tag:
    """Lu'um's facts: a live distance counter for the lowest satellite and its sunrises per day."""
    if df.empty:
        return ui.div()
    low = df.iloc[0]  # df is sorted by altitude
    speed = insights.orbital_speed_km_s(low["mean_alt_km"])
    laps = 1440 / low["period_min"]
    return readouts(
        fact("luum", ui.span(ui.span("0", class_="live-km", data_kms=f"{speed:.3f}"), " km"),
             f"travelled by {low['name']} since you opened this page: it flies at {speed:.1f} km/s, "
             f"about {speed * 3600:,.0f} km/h.", f"{low['name']} distance since you arrived"),
        fact("luum", f"{laps:.1f} sunrises",
             f"a day for {low['name']}: it circles the Earth every {low['period_min']:.0f} minutes, "
             f"so it goes from day to night about {laps:.0f} times every 24 hours.",
             f"Sunrises per day · {low['name']}"),
        fact("luum", f"{speed:.1f} km/s", f"Orbital speed of {low['name']}: it would cross Mexico "
             f"coast to coast in about {3000 / speed / 60:.0f} minutes.", "Orbital speed"),
    )


def build_glossary() -> ui.Tag:
    """Build the static glossary as a row of small cards."""
    return ui.div(*[ui.div(ui.h4(term), ui.p(d), class_="card-panel gloss") for term, d in GLOSSARY],
                  class_="gloss-row")


@module.ui
def section_ui():
    """Section layout: narrator, hero chart and readouts."""
    return section(
        "aprende", 4, "Learn", "Why do they pass when they do?",
        ui.layout_columns(
            ui.div(ui.h3("Higher = slower · Kepler's law", class_="card-title"),
                   ui.p("Each dot is a satellite the club studies; the dotted curve is Kepler's law.",
                        class_="card-caption"),
                   output_widget("kepler"), class_="card-panel hero-chart"),
            ui.div(ui.h3("Who can pass over the UPY?", class_="card-title"),
                   ui.p("Each band is the range of latitudes it flies over; in blue, those that reach 21° N.",
                        class_="card-caption"),
                   output_widget("latitude"), class_="card-panel hero-chart"),
            col_widths={"sm": 12, "lg": (6, 6)}, class_="section-row",
        ),
        ui.output_ui("facts"),
        ui.tags.details(ui.tags.summary("Glossary and full explanation"),
                        build_glossary(), ui.div(ui.output_ui("explanation"), class_="card-panel")),
        narrator="luum", message=ui.output_text("headline", inline=True),
    )


@module.server
def section_server(input, output, session, tick: reactive.Calc_):
    """Render the section's outputs on every refresh ``tick``."""
    @reactive.calc
    def orbits() -> pd.DataFrame:
        tick()
        return load_orbits()

    @render_plotly
    def kepler():
        return build_kepler_figure(orbits())

    @render_plotly
    def latitude():
        return build_latitude_figure(orbits())

    @render.text
    def headline():
        return build_headline(orbits())

    @render.ui
    def facts():
        return build_facts(orbits())

    @render.ui
    def explanation():
        return build_explanation(orbits())
