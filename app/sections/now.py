"""Section 1 · Ahora: what is above the UPY right now."""

import pandas as pd
import plotly.graph_objects as go
from shiny import module, reactive, render, ui
from shinywidgets import output_widget, render_plotly

import config
import db
import insights
from glyphs import glyph
from sections import fact, section

ISS_ID = 25544
ORBIT_ORDER = ["LEO", "MEO", "GEO", "HEO"]
WEEKDAYS = ["lun", "mar", "mié", "jue", "vie", "sáb", "dom"]
ORBIT_HELP = (
    "LEO: órbita baja (hasta ~2 000 km), donde pasan la ISS y los satélites de FM. "
    "MEO: órbita media, típica de la navegación. "
    "GEO: órbita geoestacionaria (~36 000 km), fija sobre un punto del ecuador. "
    "HEO: órbita muy elíptica, que se aleja y regresa."
)


def fmt_local(ts: pd.Timestamp) -> str:
    """Format a tz-aware timestamp as local time, e.g. ``mar 08 · 16:05``."""
    t = ts.tz_convert(config.TIMEZONE)
    return f"{WEEKDAYS[t.weekday()]} {t:%d · %H:%M}"


def fmt_wait(start_ts: pd.Timestamp) -> str:
    """Time left until ``start_ts`` as ``en 5 h 23 min`` or ``en 12 min``."""
    minutes = max(0, int((start_ts - pd.Timestamp.now(tz="UTC")).total_seconds() // 60))
    return f"en {minutes // 60} h {minutes % 60:02d} min" if minutes >= 60 else f"en {minutes} min"


def build_headline(snapshot: pd.DataFrame, catalog: pd.DataFrame, next_pass: pd.DataFrame) -> str:
    """One-sentence takeaway that opens the section (the story's conclusion first)."""
    parts = []
    if len(snapshot):
        parts.append(f"Ahora mismo hay {len(snapshot)} satélites de radioaficionado sobre la UPY.")
    visible = catalog.loc[catalog["elevation"] > 0, "name"].tolist() if len(catalog) else []
    if visible:
        verb = "está" if len(visible) == 1 else "están"
        parts.append(f"Del catálogo del club {verb} sobre el horizonte: {', '.join(visible)}.")
    else:
        parts.append("Ninguno de los satélites del club está sobre el horizonte.")
    if not next_pass.empty:
        row = next_pass.iloc[0]
        parts.append(f"Tu próxima oportunidad: {row['name']} "
                     f"({config.ACTIVITY_LABELS[row['kind']].lower()}) {fmt_wait(row['start_ts'])}.")
    return " ".join(parts)


def light_label(eclipsed: object) -> ui.TagChild:
    """Return glyph + text for illumination; a missing value means no data."""
    if pd.isna(eclipsed):
        return "—"
    return glyph("shadow", "en sombra") if eclipsed else glyph("lit", "iluminada", "is-lit")


def horizon_label(elevation: object) -> str:
    """Return the above/below horizon text for an elevation in degrees."""
    if pd.isna(elevation):
        return "—"
    return "sobre el horizonte" if elevation > 0 else "bajo el horizonte"


def status_note(note: object, eclipsed: object) -> str:
    """Return the catalog note, inferring AO-91-style operability from illumination."""
    if pd.isna(note):
        return "—"
    if str(note).startswith("Intermitente") and not pd.isna(eclipsed):
        return ("En sombra: probablemente apagado (inferencia)" if eclipsed
                else "Iluminado: probablemente operable (inferencia)")
    return str(note)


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
        SELECT s.norad_id, s.name, s.activities, s.status_note, p.elevation, p.eclipsed
        FROM satellites s
        LEFT JOIN LATERAL (
            SELECT elevation, eclipsed FROM positions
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
        "satélites de radioaficionado sobre el horizonte"
        if len(snapshot) else "Sin lectura reciente del cielo",
        ui.span("categoría 18 de N2YO · actualizado cada 60 s", class_="kpi-note"),
    )

    iss = catalog[catalog["norad_id"] == ISS_ID]
    if iss.empty or pd.isna(iss["elevation"].iloc[0]):
        iss_card = _kpi("—", "ISS: sin posición todavía")
    else:
        el, ecl = iss["elevation"].iloc[0], iss["eclipsed"].iloc[0]
        iss_card = _kpi(
            ui.span(f"{el:.0f}°", class_="data"),
            f"ISS {horizon_label(el)}",
            ui.span(light_label(ecl), " · ", "visible si es de noche" if not ecl else "no se ve: está en la sombra",
                    class_="kpi-note"),
        )

    if next_pass.empty:
        pass_card = _kpi("—", "Sin pases próximos en la base de datos")
    else:
        row = next_pass.iloc[0]
        kind = row["kind"]
        pass_card = _kpi(
            fmt_wait(row["start_ts"]),
            ui.span(row["name"], " ", ui.span(config.ACTIVITY_LABELS[kind], class_=f"tag-{kind}")),
            ui.span(f"{fmt_local(row['start_ts'])} · máx. {row['max_el']:.0f}°", class_="kpi-note"),
        )
    return ui.layout_columns(overhead, iss_card, pass_card, col_widths=(4, 4, 4))


def build_facts(snapshot: pd.DataFrame, catalog: pd.DataFrame) -> ui.Tag:
    """Xook's two facts: the oldest object overhead and how much of the catalog is sunlit."""
    cards = []
    oldest = insights.oldest_overhead(snapshot, pd.Timestamp.now(tz=config.TIMEZONE))
    if oldest:
        name, year, age = oldest
        cards.append(fact("xook", f"{age} años", f"{name}, lanzado en {year}, está sobre la UPY ahora mismo: "
                          "es el objeto de radioaficionado más antiguo a la vista y sigue en órbita."))
    known = catalog.dropna(subset=["eclipsed"])
    if len(known):
        lit = int((~known["eclipsed"].astype(bool)).sum())
        cards.append(fact("xook", f"{lit} de {len(known)}",
                          "satélites del club reciben luz del Sol en este momento. Sin Sol no se ven, "
                          "y algunos, como AO-91, ni siquiera transmiten."))
    return ui.div(*cards, class_="fact-row") if cards else ui.div()


def build_orbit_chart(snapshot: pd.DataFrame) -> go.Figure:
    """Horizontal bars with the object count per orbit class (zero classes shown as 0)."""
    counts = snapshot["orbit_class"].value_counts() if len(snapshot) else pd.Series(dtype=int)
    values = [int(counts.get(c, 0)) for c in ORBIT_ORDER]
    fig = go.Figure(go.Bar(
        x=values, y=ORBIT_ORDER, orientation="h",
        marker_color=config.COLORS["radio"],
        text=values, textposition="outside", cliponaxis=False,
        textfont={"color": config.COLORS["text"], "family": config.FONT_DATA},
        hovertemplate="%{y}: %{x} objetos<extra></extra>",
    ))
    layout = config.plotly_layout(
        height=240, showlegend=False, margin={"l": 56, "r": 32, "t": 16, "b": 32},
    )
    layout["xaxis"] = {**layout["xaxis"], "title": "Objetos sobre el horizonte", "rangemode": "tozero",
                       "dtick": 1 if max(values) < 6 else None}
    layout["yaxis"] = {**layout["yaxis"], "autorange": "reversed", "showgrid": False}
    fig.update_layout(**layout)
    return fig


def build_catalog_table(catalog: pd.DataFrame) -> ui.Tag:
    """Bootstrap table with one row per catalog satellite."""
    if catalog.empty:
        return ui.p("Aún no hay satélites en el catálogo del club.", class_="muted")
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
                        ("Satélite", "Actividad", "Elevación", "Horizonte", "Iluminación", "Estado")])
    return ui.div(ui.tags.table(ui.tags.thead(head), ui.tags.tbody(*rows), class_="table"),
                  style="overflow-x:auto")


CATALOG_NOTE = ("Ordenado por elevación: lo que puedes aprovechar ya va primero. "
                "La iluminación indica si el Sol lo alcanza; de noche, eso es lo que permite verlo.")


@module.ui
def section_ui():
    return section(
        "ahora", 1, "Ahora", "¿Qué hay sobre nosotros en este momento?",
        ui.output_ui("kpis"),
        ui.layout_columns(
            ui.div(
                ui.h3("¿A qué altura están?", class_="card-title"),
                ui.p("Objetos de radioaficionado sobre el horizonte, por tipo de órbita.", class_="card-caption"),
                output_widget("orbit_chart"),
                ui.p(ORBIT_HELP, class_="card-note"),
                class_="card-panel",
            ),
            ui.div(
                ui.h3("El catálogo del club, ahora", class_="card-title"),
                ui.output_ui("catalog_table"),
                ui.p(CATALOG_NOTE, class_="card-note"),
                class_="card-panel",
            ),
            col_widths=(5, 7), class_="section-row",
        ),
        ui.output_ui("facts"),
        narrator="xook", message=ui.output_text("headline", inline=True),
    )


@module.server
def section_server(input, output, session, tick: reactive.Calc_):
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
    def orbit_chart():
        return build_orbit_chart(snapshot())

    @render.ui
    def catalog_table():
        return build_catalog_table(catalog())
