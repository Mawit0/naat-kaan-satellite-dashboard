"""Section 4 · Aprende: why satellites pass when they do."""

import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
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


def build_orbit_figure(df: pd.DataFrame) -> go.Figure:
    """Build three side-by-side bar charts (one axis each) sharing the satellite order.

    One figure with shared y keeps the satellite labels written once and the
    rows aligned, while each x axis stays independent.
    """
    df = df.sort_values("mean_alt_km")
    fig = make_subplots(
        rows=1, cols=3, shared_yaxes=True, horizontal_spacing=0.04,
        subplot_titles=[m[1] for m in METRICS],
    )
    for col, (field, title, unit, dec) in enumerate(METRICS, start=1):
        fig.add_trace(
            go.Bar(
                x=df[field], y=df["name"], orientation="h",
                marker_color=config.COLORS["text_muted"],
                text=df[field].map(lambda v: f"{v:,.{dec}f}"),
                textposition="outside", cliponaxis=False,
                textfont={"family": config.FONT_DATA, "color": config.COLORS["text"]},
                hovertemplate=f"<b>%{{y}}</b><br>{title.split(' (')[0]}: %{{x:,.{dec}f}} {unit}<extra></extra>",
                showlegend=False,
            ),
            row=1, col=col,
        )
        top = float(df[field].max()) if len(df) else 1.0
        fig.update_xaxes(range=[0, max(top, UPY_LAT if col == 3 else 0) * 1.25],
                         gridcolor=config.COLORS["border"], showticklabels=False,
                         row=1, col=col)
    fig.add_vline(x=UPY_LAT, row=1, col=3, line_dash="dash", line_color=config.COLORS["accent"])
    # Label sits below the plot area: every bar crosses 21°, so any spot inside overlaps one.
    fig.add_annotation(
        x=UPY_LAT, xref="x3", y=0, yref="paper", yanchor="top", xanchor="left", showarrow=False,
        text="Latitud UPY 21°",
        font={"color": config.COLORS["accent"], "family": config.FONT_DATA, "size": 11},
    )
    fig.update_annotations(font={"color": config.COLORS["text_muted"], "size": 13},
                           selector=lambda a: a.text in {m[1] for m in METRICS})
    fig.update_layout(**config.plotly_layout(
        height=max(280, 40 * len(df) + 110), showlegend=False,
        margin={"l": 110, "r": 24, "t": 60, "b": 32},
    ))
    fig.update_yaxes(tickfont={"color": config.COLORS["text"], "family": config.FONT_TEXT},
                     gridcolor=config.COLORS["border"])
    return fig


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
    """Build the static glossary."""
    return ui.div(
        ui.h3("Glosario"),
        ui.tags.dl(*[x for term, d in GLOSSARY for x in (ui.tags.dt(term), ui.tags.dd(d, class_="muted"))]),
    )


@module.ui
def section_ui():
    return section(
        "aprende", 4, "Aprende", "¿Por qué pasa cuando pasa?",
        ui.div(output_widget("orbit_chart"), class_="card-panel"),
        ui.output_ui("facts"),
        ui.layout_columns(
            ui.div(ui.output_ui("explanation"), class_="card-panel"),
            ui.div(build_glossary(), class_="card-panel"),
            col_widths={"sm": 12, "lg": (7, 5)},
        ),
        narrator="luum", message="Más alto significa más lento y más tiempo a la vista. Nuestros satélites lo demuestran.",
    )


@module.server
def section_server(input, output, session, tick: reactive.Calc_):
    @reactive.calc
    def orbits() -> pd.DataFrame:
        tick()
        return load_orbits()

    @render_plotly
    def orbit_chart():
        return build_orbit_figure(orbits())

    @render.ui
    def facts():
        return build_facts(orbits())

    @render.ui
    def explanation():
        return build_explanation(orbits())
