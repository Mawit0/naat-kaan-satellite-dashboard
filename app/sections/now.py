"""Section 1 · Now (#ahora): what is above the UPY right now."""

import pandas as pd
import plotly.graph_objects as go
from shiny import module, reactive, render, ui
from shinywidgets import output_widget, render_plotly

import config
import db
import insights
from glyphs import glyph
from sections import fact, readouts, section

ISS_ID = 25544
ORBIT_ORDER = ["LEO", "MEO", "GEO", "HEO"]
WEEKDAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
ORBIT_HELP = (
    "LEO: low orbit (up to ~2,000 km), home of the ISS and the FM satellites. "
    "MEO: medium orbit, typical of navigation. "
    "GEO: geostationary orbit (~36,000 km), fixed over one point of the equator. "
    "HEO: highly elliptical orbit that swings far out and comes back."
)


def fmt_local(ts: pd.Timestamp) -> str:
    """Format a tz-aware timestamp as local time, e.g. ``Tue 08 · 16:05``."""
    t = ts.tz_convert(config.TIMEZONE)
    return f"{WEEKDAYS[t.weekday()]} {t:%d · %H:%M}"


def fmt_wait(start_ts: pd.Timestamp) -> str:
    """Time left until ``start_ts`` as ``in 5 h 23 min`` or ``in 12 min``."""
    minutes = max(0, int((start_ts - pd.Timestamp.now(tz="UTC")).total_seconds() // 60))
    return f"in {minutes // 60} h {minutes % 60:02d} min" if minutes >= 60 else f"in {minutes} min"


def build_headline(snapshot: pd.DataFrame, catalog: pd.DataFrame, next_pass: pd.DataFrame) -> str:
    """One-sentence takeaway that opens the section (the story's conclusion first)."""
    parts = []
    if len(snapshot):
        parts.append(f"Right now {len(snapshot)} amateur-radio satellites are over the UPY.")
    visible = catalog.loc[catalog["elevation"] > 0, "name"].tolist() if len(catalog) else []
    if visible:
        parts.append(f"Club satellites above the horizon: {', '.join(visible)}.")
    else:
        parts.append("None of the six tracked satellites is above the horizon.")
    if not next_pass.empty:
        row = next_pass.iloc[0]
        parts.append(f"Your next chance: {row['name']} "
                     f"({config.ACTIVITY_LABELS[row['kind']].lower()}) {fmt_wait(row['start_ts'])}.")
    return " ".join(parts)


def light_label(eclipsed: object) -> ui.TagChild:
    """Return glyph + text for illumination; a missing value means no data."""
    if pd.isna(eclipsed):
        return "—"
    return glyph("shadow", "in shadow") if eclipsed else glyph("lit", "sunlit", "is-lit")


def horizon_label(elevation: object) -> str:
    """Return the above/below horizon text for an elevation in degrees."""
    if pd.isna(elevation):
        return "—"
    return "above horizon" if elevation > 0 else "below horizon"


def status_note(note: object, eclipsed: object) -> str:
    """Return the catalog note, inferring AO-91-style operability from illumination."""
    if pd.isna(note):
        return "—"
    if str(note).startswith("Intermitente") and not pd.isna(eclipsed):
        return ("In shadow: probably off (inference)" if eclipsed
                else "Sunlit: probably operating (inference)")
    return str(config.en(note))


def load_snapshot() -> pd.DataFrame:
    """Objects in the most recent ``above_snapshot``, with their orbit class."""
    return db.query(
        "SELECT norad_id, name, orbit_class, launch_date FROM above_snapshot "
        "WHERE fetched_at = (SELECT max(fetched_at) FROM above_snapshot)"
    )


def load_catalog() -> pd.DataFrame:
    """Club catalog with each satellite's latest position at or before now()."""
    return db.query(
        """
        SELECT s.norad_id, s.name, s.activities, s.status_note, p.azimuth, p.elevation, p.eclipsed,
               (SELECT min(start_ts) FROM passes WHERE norad_id = s.norad_id AND start_ts > now()) AS next_ts
        FROM satellites s
        LEFT JOIN LATERAL (
            SELECT azimuth, elevation, eclipsed FROM positions
            WHERE norad_id = s.norad_id AND ts <= now()
            ORDER BY ts DESC LIMIT 1
        ) p ON true
        ORDER BY s.name
        """
    )


def load_next_pass() -> pd.DataFrame:
    """The soonest pass starting after now(), across the whole catalog."""
    return db.query(
        "SELECT s.name, p.kind, p.start_ts, p.max_el FROM passes p JOIN satellites s USING (norad_id) "
        "WHERE p.start_ts > now() ORDER BY p.start_ts LIMIT 1"
    )


def _kpi(value: ui.TagChild, label: ui.TagChild, extra: ui.TagChild = "") -> ui.Tag:
    return ui.div(
        ui.div(value, class_="kpi-value"),
        ui.div(label, class_="kpi-label"),
        extra,
        class_="card-panel",
    )


def build_kpis(snapshot: pd.DataFrame, catalog: pd.DataFrame, next_pass: pd.DataFrame) -> ui.Tag:
    """Three KPI cards: objects overhead, ISS now, next pass."""
    overhead = _kpi(
        str(len(snapshot)) if len(snapshot) else "—",
        "amateur-radio satellites above the horizon"
        if len(snapshot) else "No recent sky reading",
        ui.span("N2YO category 18 · updated every 60 s", class_="kpi-note"),
    )

    iss = catalog[catalog["norad_id"] == ISS_ID]
    if iss.empty or pd.isna(iss["elevation"].iloc[0]):
        iss_card = _kpi("—", "ISS: no position yet")
    else:
        el, ecl = iss["elevation"].iloc[0], iss["eclipsed"].iloc[0]
        iss_card = _kpi(
            ui.span(f"{el:.0f}°", class_="data"),
            f"ISS {horizon_label(el)}",
            ui.span(light_label(ecl), " · ", "visible if it is night" if not ecl else "not visible: in Earth's shadow",
                    class_="kpi-note"),
        )

    if next_pass.empty:
        pass_card = _kpi("—", "No upcoming passes in the database")
    else:
        row = next_pass.iloc[0]
        kind = row["kind"]
        pass_card = _kpi(
            fmt_wait(row["start_ts"]),
            ui.span(row["name"], " ", ui.span(config.ACTIVITY_LABELS[kind], class_=f"tag-{kind}")),
            ui.span(f"{fmt_local(row['start_ts'])} · max {row['max_el']:.0f}°", class_="kpi-note"),
        )
    return ui.TagList(overhead, iss_card, pass_card)


def build_facts(snapshot: pd.DataFrame, catalog: pd.DataFrame) -> ui.Tag:
    """Xook's two facts: the oldest object overhead and how much of the catalog is sunlit."""
    cards = []
    oldest = insights.oldest_overhead(snapshot, pd.Timestamp.now(tz=config.TIMEZONE))
    if oldest:
        name, year, age = oldest
        cards.append(fact("xook", f"{age} years", f"{name}, launched in {year}, is over the UPY right now: "
                          "the oldest amateur-radio object in view, and still in orbit.",
                          "Oldest object overhead"))
    known = catalog.dropna(subset=["eclipsed"])
    if len(known):
        lit = int((~known["eclipsed"].astype(bool)).sum())
        cards.append(fact("xook", f"{lit} of {len(known)}",
                          "tracked satellites are in sunlight right now. Without sunlight you can't see them, "
                          "and some, like AO-91, don't even transmit.", "Tracked satellites in sunlight"))
    return readouts(*cards) if cards else ui.div()


RADAR_HORIZON = 90  # radial value of the horizon; the band beyond it holds satellites below it


def build_radar(catalog: pd.DataFrame) -> go.Figure:
    """Sky radar seen from the UPY: club satellites at their real azimuth/elevation.

    Above the horizon a satellite sits at r = 90 - elevation (zenith at the center). Below it,
    it waits on the outer ring, in the direction where it is, labeled with its next pass.
    """
    fig = go.Figure()
    known = catalog.dropna(subset=["azimuth", "elevation"])
    for up in (False, True):
        d = known[(known["elevation"] > 0) == up].sort_values("azimuth")
        if d.empty:
            continue
        # Waiting satellites alternate inside/outside the ring so neighbours' labels don't collide.
        alt = [i % 2 for i in range(len(d))]
        color = [config.ACTIVITY_COLORS["visual" if list(a) == ["visual"] else "radio"] for a in d["activities"]]
        r = (90 - d["elevation"]) if up else [RADAR_HORIZON + (8 if a else 2) for a in alt]
        label = (d["name"] + " · " + d["elevation"].map(lambda e: f"{e:.0f}°")) if up else \
            d.apply(lambda x: f"{x['name']} · {fmt_wait(x['next_ts'])}" if pd.notna(x["next_ts"]) else x["name"], axis=1)
        lit = ~d["eclipsed"].fillna(False).astype(bool)
        fig.add_trace(go.Scatterpolar(
            theta=d["azimuth"], r=r, mode="markers+text", text=label,
            textposition="top center" if up else ["bottom center" if a else "top center" for a in alt],
            textfont={"family": config.FONT_DATA, "size": 13 if up else 11,
                      "color": config.COLORS["text"] if up else config.COLORS["text_muted"]},
            marker={"size": 16 if up else 9, "color": color, "opacity": 1 if up else .55,
                    "symbol": ["circle" if l else "circle-open" for l in lit],
                    "line": {"color": config.COLORS["text"] if up else color, "width": 1.5}},
            customdata=d[["elevation"]].assign(luz=lit.map({True: "sunlit", False: "in shadow"})),
            hovertemplate="<b>%{text}</b><br>Azimuth %{theta:.0f}° · elevation %{customdata[0]:.0f}°"
                          "<br>%{customdata[1]}<extra></extra>",
            showlegend=False,
        ))
    axis_font = {"color": config.COLORS["text_muted"], "family": config.FONT_DATA}
    grid = {"gridcolor": "rgba(16,185,129,.18)", "linecolor": "rgba(16,185,129,.35)"}
    compass8 = {0: "N", 45: "NE", 90: "E", 135: "SE", 180: "S", 225: "SW", 270: "W", 315: "NW"}
    fig.update_layout(**config.plotly_layout(
        height=560, showlegend=False, margin={"l": 50, "r": 50, "t": 50, "b": 50},
        polar={
            "bgcolor": "rgba(16,185,129,.03)",
            "angularaxis": {**grid, "direction": "clockwise", "rotation": 90, "tickmode": "array",
                            "tickvals": list(compass8), "ticktext": list(compass8.values()), "tickfont": axis_font},
            "radialaxis": {**grid, "range": [0, RADAR_HORIZON + 12], "tickmode": "array",
                           "tickvals": [30, 60, RADAR_HORIZON], "showticklabels": False},
        },
    ))
    return fig


def build_orbit_chart(snapshot: pd.DataFrame) -> go.Figure:
    """Horizontal bars with the object count per orbit class (zero classes shown as 0)."""
    counts = snapshot["orbit_class"].value_counts() if len(snapshot) else pd.Series(dtype=int)
    values = [int(counts.get(c, 0)) for c in ORBIT_ORDER]
    fig = go.Figure(go.Bar(
        x=values, y=ORBIT_ORDER, orientation="h",
        marker_color=config.COLORS["radio"],
        text=values, textposition="outside", cliponaxis=False,
        textfont={"color": config.COLORS["text"], "family": config.FONT_DATA},
        hovertemplate="%{y}: %{x} objects<extra></extra>",
    ))
    layout = config.plotly_layout(
        height=170, showlegend=False, margin={"l": 44, "r": 30, "t": 4, "b": 20},
    )
    layout["xaxis"] = {**layout["xaxis"], "rangemode": "tozero", "showticklabels": False}
    layout["yaxis"] = {**layout["yaxis"], "autorange": "reversed", "showgrid": False}
    fig.update_layout(**layout)
    return fig


def build_catalog_table(catalog: pd.DataFrame) -> ui.Tag:
    """Bootstrap table with one row per catalog satellite."""
    if catalog.empty:
        return ui.p("No satellites in the study catalog yet.", class_="muted")
    rows = []
    # Highest first: what you can use right now leads the table.
    for r in catalog.sort_values("elevation", ascending=False, na_position="last").itertuples():
        tags = [ui.span(config.ACTIVITY_LABELS[a], class_=f"tag-{a}", style="margin-right:.25rem")
                for a in r.activities]
        elev = "—" if pd.isna(r.elevation) else f"{r.elevation:.0f}°"
        rows.append(ui.tags.tr(
            ui.tags.td(r.name), ui.tags.td(*tags),
            ui.tags.td(elev, class_="data"),
            ui.tags.td(horizon_label(r.elevation) if pd.isna(r.elevation) else
                       glyph("above" if r.elevation > 0 else "below", horizon_label(r.elevation),
                             "is-up" if r.elevation > 0 else "")),
            ui.tags.td(light_label(r.eclipsed)),
            ui.tags.td(status_note(r.status_note, r.eclipsed)),
        ))
    head = ui.tags.tr(*[ui.tags.th(h) for h in
                        ("Satellite", "Activity", "Elevation", "Horizon", "Light", "Status")])
    return ui.div(ui.tags.table(ui.tags.thead(head), ui.tags.tbody(*rows), class_="table"),
                  style="overflow-x:auto")


CATALOG_NOTE = ("Sorted by elevation: what you can use right now comes first. "
                "Light tells whether sunlight reaches it; at night, that is what makes it visible.")


@module.ui
def section_ui():
    """Section layout: narrator, hero chart and readouts."""
    return section(
        "ahora", 1, "Now", "What is above us right now?",
        ui.layout_columns(
            ui.div(
                ui.h3("UPY radar · live sky", class_="card-title"),
                ui.p("Center = straight overhead · outer ring = below the horizon, with its next arrival · "
                     "filled = sunlit.", class_="card-caption"),
                ui.div(output_widget("radar"), ui.div(class_="radar-sweep"), class_="radar-wrap"),
                class_="card-panel hero-chart",
            ),
            ui.div(
                ui.output_ui("kpis", class_="side-stack"),
                ui.div(ui.h3("Orbit regime overhead", class_="card-title"), output_widget("orbit_chart"),
                       ui.tags.details(ui.tags.summary("LEO, MEO, GEO, HEO?"), ui.p(ORBIT_HELP, class_="card-note")),
                       class_="card-panel"),
                class_="side-stack",
            ),
            col_widths={"sm": 12, "lg": (8, 4)}, class_="section-row",
        ),
        ui.output_ui("facts"),
        ui.tags.details(ui.tags.summary("Satellites studied by the club"),
                        ui.div(ui.output_ui("catalog_table"), ui.p(CATALOG_NOTE, class_="card-note"), class_="card-panel")),
        narrator="xook", message=ui.output_text("headline", inline=True),
    )


@module.server
def section_server(input, output, session, tick: reactive.Calc_):
    """Render the section's outputs on every refresh ``tick``."""
    @reactive.calc
    def snapshot() -> pd.DataFrame:
        tick()
        return load_snapshot()

    @reactive.calc
    def catalog() -> pd.DataFrame:
        tick()
        return load_catalog()

    @reactive.calc
    def next_pass() -> pd.DataFrame:
        tick()
        return load_next_pass()

    @render.text
    def headline():
        return build_headline(snapshot(), catalog(), next_pass())

    @render.ui
    def kpis():
        return build_kpis(snapshot(), catalog(), next_pass())

    @render.ui
    def facts():
        return build_facts(snapshot(), catalog())

    @render_plotly
    def radar():
        return build_radar(catalog())

    @render_plotly
    def orbit_chart():
        return build_orbit_chart(snapshot())

    @render.ui
    def catalog_table():
        return build_catalog_table(catalog())
