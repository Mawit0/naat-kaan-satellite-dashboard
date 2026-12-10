"""Section 4 · Aprende: why satellites pass when they do."""

import pandas as pd
import plotly.graph_objects as go
from shiny import module, reactive, render, ui
from shinywidgets import output_widget, render_plotly

import config
import db
import insights
from sections import fact, section

UPY_LAT = 21.03

# (column, panel title, unit, decimals)
METRICS = [
    ("mean_alt_km", "Altitud media (km)", "km", 0),
    ("period_min", "Periodo orbital (min)", "min", 1),
    ("inclination_deg", "Inclinación (°)", "°", 1),
]

GLOSSARY = [
    ("TLE", "Dos líneas de texto con los parámetros de la órbita de un satélite; con ellas se calcula dónde está en cada momento."),
    ("Azimut", "Dirección en el horizonte donde aparece el satélite: 0° es el norte, 90° el este, 180° el sur, 270° el oeste."),
    ("Elevación", "Altura sobre el horizonte: 0° es justo en el horizonte y 90° exactamente sobre tu cabeza."),
    ("Magnitud", "Brillo aparente. Mientras más baja (o negativa), más brillante se ve."),
    ("Eclipse", "Cuando el satélite entra en la sombra de la Tierra: deja de recibir luz del Sol y no se ve a simple vista."),
    ("LEO / MEO / GEO", "Órbita baja (hasta ~2,000 km), media (entre ~2,000 y ~35,786 km) y geoestacionaria (~35,786 km, el satélite parece quieto en el cielo)."),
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


CAPTIONS = {
    "mean_alt_km": "Más alto = pasos más largos, pero señal más débil.",
    "period_min": "Lo que tarda en dar una vuelta completa a la Tierra.",
    "inclination_deg": "La línea marca la latitud de la UPY: con una inclinación menor, el satélite casi no nos visita.",
}
BAR_COLOR = "#64748B"  # neutral slate: these bars compare satellites, not radio vs. photo


def build_metric_figure(df: pd.DataFrame, field: str, title: str, unit: str, dec: int) -> go.Figure:
    """One bar chart (one axis) for a single orbital parameter, satellites sorted by altitude."""
    df = df.sort_values("mean_alt_km")
    fig = go.Figure(go.Bar(
        x=df[field], y=df["name"], orientation="h", marker_color=BAR_COLOR,
        text=df[field].map(lambda v: f"{v:,.{dec}f}"), textposition="outside", cliponaxis=False,
        textfont={"family": config.FONT_DATA, "color": config.COLORS["text"]},
        hovertemplate=f"<b>%{{y}}</b><br>{title.split(' (')[0]}: %{{x:,.{dec}f}} {unit}<extra></extra>",
    ))
    top = float(df[field].max()) if len(df) else 1.0
    layout = config.plotly_layout(height=max(230, 34 * len(df) + 50), showlegend=False,
                                  margin={"l": 78, "r": 44, "t": 8, "b": 28})
    layout["xaxis"] = {**layout["xaxis"], "range": [0, max(top, UPY_LAT) * 1.25], "showticklabels": False}
    layout["yaxis"] = {**layout["yaxis"], "autorange": "reversed", "showgrid": False,
                       "tickfont": {"color": config.COLORS["text"], "family": config.FONT_TEXT}}
    fig.update_layout(**layout)
    if field == "inclination_deg":
        fig.add_vline(x=UPY_LAT, line_dash="dash", line_color=config.COLORS["accent"])
        fig.add_annotation(x=UPY_LAT, y=0, yref="paper", yanchor="top", xanchor="left", showarrow=False,
                           text="Latitud UPY 21°",
                           font={"color": config.COLORS["accent"], "family": config.FONT_DATA, "size": 11})
    return fig


def build_headline(df: pd.DataFrame) -> str:
    """Lu'um's takeaway: the ISS numbers and why inclination decides who visits the UPY."""
    iss = df[df["name"] == "ISS"]
    if df.empty or iss.empty:
        return "Más alto significa más lento y más tiempo a la vista. Nuestros satélites lo demuestran."
    r = iss.iloc[0]
    low_incl = df.loc[df["inclination_deg"].idxmin()]
    return (f"La ISS va a {r['mean_alt_km']:,.0f} km y da una vuelta cada {r['period_min']:.0f} min. "
            f"Como su inclinación ({r['inclination_deg']:.1f}°) supera nuestra latitud ({UPY_LAT:.0f}°), "
            f"cruza sobre la UPY varias veces al día; {low_incl['name']} ({low_incl['inclination_deg']:.1f}°) "
            "apenas nos alcanza.")


def build_explanation(df: pd.DataFrame) -> ui.Tag:
    """Build the explanatory text; every figure comes from ``df``."""
    if df.empty:
        return ui.p("Aún no hay datos orbitales; vuelve en unos minutos.", class_="muted")
    low, high = df.loc[df["mean_alt_km"].idxmin()], df.loc[df["mean_alt_km"].idxmax()]
    near = df.loc[(df["inclination_deg"] - UPY_LAT).abs().idxmin()]
    polar = df[df["inclination_deg"] > 90].sort_values("inclination_deg")

    kepler = (
        f"Cuanto más alto está un satélite, más lento se mueve y más largo es su camino: "
        f"es la tercera ley de Kepler. {low['name']}, a {low['mean_alt_km']:,.0f} km, "
        f"da una vuelta a la Tierra en {low['period_min']:,.1f} minutos; "
        f"{high['name']}, a {high['mean_alt_km']:,.0f} km, tarda {high['period_min']:,.1f}."
    )
    incl = (
        f"La inclinación es el ángulo de la órbita respecto al ecuador, y marca la latitud máxima "
        f"que el satélite sobrevuela. Ucú está a {UPY_LAT:.0f}° N, así que {near['name']} "
        f"(inclinación {near['inclination_deg']:.1f}°) es el que más tiempo pasa cerca de nuestra "
        f"latitud: sus giros hacia el norte se \"frenan\" justo por aquí y nos visita seguido."
    )
    if len(polar):
        names = ", ".join(f"{r['name']}, {r['inclination_deg']:.1f}°" for _, r in polar.iterrows())
        incl += (f" Con más de 90° la órbita es polar o heliosíncrona ({names}): "
                 "cruza cerca de los polos y, con el giro de la Tierra, termina cubriendo todo el planeta.")
    passes = (
        f"Un satélite más alto ve un área más grande de la Tierra, como quien se asoma desde un "
        f"piso más alto: aparece antes por el horizonte y tarda más en esconderse. Por eso "
        f"{high['name']} ({high['mean_alt_km']:,.0f} km) deja pasos más largos que "
        f"{low['name']} ({low['mean_alt_km']:,.0f} km)."
    )
    return ui.div(
        ui.h3("Altitud y periodo"), ui.p(kepler),
        ui.h3("Inclinación y latitud"), ui.p(incl),
        ui.h3("Altura y duración de los pasos"), ui.p(passes),
    )


def build_facts(df: pd.DataFrame) -> ui.Tag:
    """Lu'um's facts: a live distance counter for the lowest satellite and its sunrises per day."""
    if df.empty:
        return ui.div()
    low = df.iloc[0]  # df is sorted by altitude
    speed = insights.orbital_speed_km_s(low["mean_alt_km"])
    laps = 1440 / low["period_min"]
    return ui.div(
        fact("luum", ui.span(ui.span("0", class_="live-km", data_kms=f"{speed:.3f}"), " km"),
             f"ha recorrido {low['name']} desde que abriste esta página: va a {speed:.1f} km/s, "
             f"unas {speed * 3600:,.0f} km/h."),
        fact("luum", f"{laps:.1f} amaneceres",
             f"ve {low['name']} cada día: da una vuelta a la Tierra cada {low['period_min']:.0f} minutos, "
             f"así que pasa del día a la noche unas {laps:.0f} veces cada 24 horas."),
        class_="fact-row",
    )


def build_glossary() -> ui.Tag:
    """Build the static glossary as a row of small cards."""
    return ui.div(*[ui.div(ui.h4(term), ui.p(d), class_="card-panel gloss") for term, d in GLOSSARY],
                  class_="gloss-row")


@module.ui
def section_ui():
    charts = [
        ui.div(ui.h3(title, class_="card-title"), ui.p(CAPTIONS[field], class_="card-caption"),
               output_widget(f"chart_{field}"), class_="card-panel")
        for field, title, _, _ in METRICS
    ]
    return section(
        "aprende", 4, "Aprende", "¿Por qué pasan cuando pasan?",
        ui.layout_columns(*charts, col_widths={"sm": 12, "lg": (4, 4, 4)}, class_="section-row"),
        ui.output_ui("facts"),
        build_glossary(),
        ui.tags.details(ui.tags.summary("Leer la explicación completa"),
                        ui.div(ui.output_ui("explanation"), class_="card-panel")),
        narrator="luum", message=ui.output_text("headline", inline=True),
    )


@module.server
def section_server(input, output, session, tick: reactive.Calc_):
    @reactive.calc
    def orbits() -> pd.DataFrame:
        tick()
        return load_orbits()

    def _chart(field: str, title: str, unit: str, dec: int):
        def fn():
            return build_metric_figure(orbits(), field, title, unit, dec)
        fn.__name__ = f"chart_{field}"  # the renderer takes its output id from the function name
        return render_plotly(fn)

    charts = [_chart(*m) for m in METRICS]  # noqa: F841 (kept referenced so they stay registered)

    @render.text
    def headline():
        return build_headline(orbits())

    @render.ui
    def facts():
        return build_facts(orbits())

    @render.ui
    def explanation():
        return build_explanation(orbits())
