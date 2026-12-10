"""Section 2 · Ventanas: upcoming radio and photo opportunities."""

import pandas as pd
import plotly.graph_objects as go
from shiny import module, reactive, render, ui
from shinywidgets import output_widget, render_plotly

import config
import db
import insights
from sections import fact, section

ALL = "Todos"
_DAYS = ["lun", "mar", "mié", "jue", "vie", "sáb", "dom"]
# Direct labels only on bars tall enough to be worth it; the rest stay in the tooltip.
_LABEL_MIN_EL = 45


def fmt_local(ts: pd.Timestamp) -> str:
    """Format a local timestamp like ``mar 08 · 16:05`` without relying on the system locale."""
    return f"{_DAYS[ts.weekday()]} {ts:%d · %H:%M}"


def load_satellites() -> list[str]:
    """Return catalog satellite names, sorted."""
    return db.query("SELECT name FROM satellites ORDER BY name")["name"].tolist()


def load_passes() -> pd.DataFrame:
    """Passes ending in the future and starting within the horizon, with local times and row labels.

    A satellite with both kinds in the horizon (e.g. the ISS) gets one row per kind,
    so overlapping radio and photo bars never hide each other.
    """
    df = db.query(
        """
        SELECT s.name, p.kind, p.start_ts, p.end_ts, p.max_ts, p.max_el, p.mag, p.duration_s
        FROM passes p JOIN satellites s USING (norad_id)
        WHERE p.end_ts > now() AND p.start_ts < now() + make_interval(hours => %s)
        ORDER BY p.start_ts
        """,
        (config.PASS_HORIZON_H,),
    )
    if df.empty:
        return df.assign(row=pd.Series(dtype=str))
    for col in ("start_ts", "end_ts", "max_ts"):
        df[col] = db.to_local(df[col])
    multi = df.groupby("name")["kind"].transform("nunique") > 1
    suffix = " · " + df["kind"].map(config.ACTIVITY_LABELS)
    df["row"] = df["name"].where(~multi, df["name"] + suffix)
    return df


def filter_passes(df: pd.DataFrame, kinds: list[str], satellite: str) -> pd.DataFrame:
    """Keep passes of the selected activities and satellite (``ALL`` = every satellite)."""
    out = df[df["kind"].isin(kinds)]
    if satellite != ALL:
        out = out[out["name"] == satellite]
    return out


def _plural(n: int, singular: str, plural: str) -> str:
    return f"{n} {singular if n == 1 else plural}"


def build_summary(df: pd.DataFrame) -> str:
    """Sentence summarising the filtered passes; a friendly message when there are none."""
    if df.empty:
        return f"No hay ventanas con estos filtros en las próximas {config.PASS_HORIZON_H} h."
    counts = df["kind"].value_counts()
    parts = [
        _plural(counts[k], f"ventana de {name}", f"ventanas de {name}")
        for k, name in (("radio", "radio"), ("visual", "foto"))
        if counts.get(k, 0)
    ]
    if len(parts) == 2:  # second clause drops the noun: "12 ventanas de radio y 5 de foto"
        parts[1] = f"{counts['visual']} de foto"
    best = df.loc[df["max_el"].idxmax()]
    return (
        f"Próximas {config.PASS_HORIZON_H} h: {' y '.join(parts)}. "
        f"La de mayor elevación: {best['name']}, {fmt_local(best['start_ts'])}, "
        f"a {best['max_el']:.0f}°."
    )


def build_chart(df: pd.DataFrame) -> go.Figure:
    """Gantt of passes: one row per satellite (or satellite and kind), colored by activity."""
    fig = go.Figure()
    if not df.empty:
        # Rows ordered by next pass; first row at the top.
        order = df.groupby("row")["start_ts"].min().sort_values().index.tolist()
        for kind, label in config.ACTIVITY_LABELS.items():
            d = df[df["kind"] == kind]
            if d.empty:
                continue
            tail = d["mag"].map(
                lambda m: "<br>Magnitud: " + ("desconocida" if pd.isna(m) else f"{m:.1f}")
            ) if kind == "visual" else ""
            customdata = pd.DataFrame({
                "row": d["row"],
                "start": d["start_ts"].map(fmt_local),
                "end": d["end_ts"].map(fmt_local),
                "dur": (d["duration_s"] / 60).round(1),
                "el": d["max_el"].round(0),
                "tail": tail,
            })
            hovertemplate = (
                "<b>%{customdata[0]}</b><br>Inicio: %{customdata[1]}<br>Fin: %{customdata[2]}"
                "<br>Duración: %{customdata[3]} min<br>Elevación máxima: %{customdata[4]}°"
                "%{customdata[5]}<extra></extra>"
            )
            fig.add_trace(go.Bar(
                name=label,
                legendgroup=kind,
                y=d["row"],
                # Bar spans the whole pass; for visual passes duration_s is only the visible part.
                x=(d["end_ts"] - d["start_ts"]).dt.total_seconds() * 1000,
                base=d["start_ts"].dt.tz_localize(None),
                orientation="h",
                marker={"color": config.ACTIVITY_COLORS[kind]},
                text=d["max_el"].map(lambda e: f"{e:.0f}°" if e >= _LABEL_MIN_EL else ""),
                textposition="outside",
                textfont={"color": config.COLORS["text_muted"], "family": config.FONT_DATA, "size": 11},
                cliponaxis=False,
                customdata=customdata,
                hovertemplate=hovertemplate,
            ))
            # A few-minute pass is under 1 px wide on a 48 h axis; the peak marker keeps it visible.
            fig.add_trace(go.Scatter(
                legendgroup=kind,
                showlegend=False,
                y=d["row"],
                x=d["max_ts"].dt.tz_localize(None),
                mode="markers",
                marker={"color": config.ACTIVITY_COLORS[kind], "size": 9,
                        "line": {"color": config.COLORS["surface"], "width": 2}},
                customdata=customdata,
                hovertemplate=hovertemplate,
            ))
        fig.update_yaxes(categoryorder="array", categoryarray=order, autorange="reversed")
    now = pd.Timestamp.now(tz=config.TIMEZONE).tz_localize(None)
    fig.add_shape(
        type="line", x0=now, x1=now, xref="x", y0=0, y1=1, yref="paper",
        line={"color": config.COLORS["accent"], "width": 2},
    )
    fig.add_annotation(
        x=now, y=1, xref="x", yref="paper", text="ahora", showarrow=False, yanchor="bottom",
        font={"color": config.COLORS["text"], "size": 12},
    )
    height = 120 + 34 * df["row"].nunique() if not df.empty else 160
    fig.update_layout(**config.plotly_layout(
        height=height,
        margin={"l": 110, "r": 32, "t": 32, "b": 40},
        barmode="overlay",
        xaxis={
            **config.plotly_layout()["xaxis"], "type": "date", "tickformat": "%d/%m · %H:%M",  # %a would render English weekday names
            "range": [now - pd.Timedelta(hours=1), now + pd.Timedelta(hours=config.PASS_HORIZON_H)],
        },
        yaxis={**config.plotly_layout()["yaxis"], "showgrid": False},
        legend={"orientation": "h", "y": -0.15, "font": {"color": config.COLORS["text_muted"]}},
    ))
    return fig


def build_facts(df: pd.DataFrame) -> ui.Tag:
    """Xook's facts about the next 48 h: why so few ISS passes are visible, and the busiest satellite."""
    cards = []
    share = insights.visibility_share(df)
    if share:
        seen, total = share
        cards.append(fact("xook", f"{seen} de {total}",
                          "pasadas de la ISS se pueden ver a simple vista. Las demás ocurren de día o con la "
                          "estación en la sombra de la Tierra: para verla hace falta cielo oscuro y satélite iluminado."))
    top = insights.busiest(df)
    if top:
        name, n = top
        cards.append(fact("xook", f"{n} ventanas",
                          f"tiene {name} en las próximas {config.PASS_HORIZON_H} h, el que más visita la UPY. "
                          "Si es tu primera vez con la radio, es el más fácil de encontrar."))
    return ui.div(*cards, class_="fact-row") if cards else ui.div()


@module.ui
def section_ui():
    return section(
        "ventanas", 2, "Ventanas", "¿Cuándo es mi próxima oportunidad?",
        ui.div(
            ui.input_checkbox_group(
                "kinds", None,
                {k: v for k, v in config.ACTIVITY_LABELS.items()},
                selected=list(config.ACTIVITY_LABELS), inline=True,
            ),
            ui.input_select("sat", None, [ALL]),
            class_="filter-bar",
        ),
        ui.div(
            ui.h3("Ventanas de las próximas 48 horas", class_="card-title"),
            ui.p("Cada barra es un paso de principio a fin; el punto marca el momento más alto. "
                 "Los grados solo aparecen en los pasos de 45° o más.", class_="card-caption"),
            output_widget("chart"),
            ui.p("Azul = radio · ámbar = foto · línea verde = ahora · pasa el cursor para ver la hora exacta.",
                 class_="card-note"),
            class_="card-panel",
        ),
        ui.output_ui("facts"),
        narrator="xook", message=ui.output_text("summary", inline=True),
    )


@module.server
def section_server(input, output, session, tick: reactive.Calc_):
    @reactive.calc
    def passes() -> pd.DataFrame:
        tick()
        return load_passes()

    @reactive.calc
    def filtered() -> pd.DataFrame:
        return filter_passes(passes(), list(input.kinds()), input.sat())

    @reactive.effect
    def _refresh_satellites():
        tick()
        with reactive.isolate():
            current = input.sat()
        ui.update_select("sat", choices=[ALL, *load_satellites()], selected=current)

    @render.text
    def summary():
        return build_summary(filtered())

    @render.ui
    def facts():
        return build_facts(passes())

    @render_plotly
    def chart():
        return build_chart(filtered())
