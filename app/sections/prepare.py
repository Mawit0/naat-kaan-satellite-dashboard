"""Section 3 · Prepárate: where to point and for how long."""

from datetime import datetime, timezone

import pandas as pd
import plotly.graph_objects as go
from shiny import module, reactive, render, ui
from shinywidgets import output_widget, render_plotly

import config
import db
import insights
from sections import fact, section

COMPASS_16 = ["N", "NNE", "NE", "ENE", "E", "ESE", "SE", "SSE",
              "S", "SSO", "SO", "OSO", "O", "ONO", "NO", "NNO"]
COMPASS_8 = {0: "N", 45: "NE", 90: "E", 135: "SE", 180: "S", 225: "SO", 270: "O", 315: "NO"}
WEEKDAYS = ["lun", "mar", "mié", "jue", "vie", "sáb", "dom"]
TRACK_NOTE = "Trayectoria aproximada (3 puntos): aún no hay el detalle cada 10 s."


def compass(azimuth: float) -> str:
    """Return the 16-point Spanish compass abbreviation for an azimuth in degrees."""
    return COMPASS_16[int(round((azimuth % 360) / 22.5)) % 16]


def fmt_when(ts: pd.Timestamp) -> str:
    """Format a timestamp as local 'mar 08 · 16:05'."""
    local = pd.Timestamp(ts).tz_convert(config.TIMEZONE)
    return f"{WEEKDAYS[local.weekday()]} {local:%d} · {local:%H:%M}"


def pass_key(row: pd.Series) -> str:
    """Return the stable selector key of a pass: norad_id|kind|start_ts ISO."""
    return f"{row['norad_id']}|{row['kind']}|{pd.Timestamp(row['start_ts']).isoformat()}"


def pass_label(row: pd.Series) -> str:
    """Return the selector label, e.g. 'SO-50 · Radio · mar 08 · 16:05 · 70°'."""
    return (f"{row['name']} · {config.ACTIVITY_LABELS[row['kind']]} · "
            f"{fmt_when(row['start_ts'])} · {row['max_el']:.0f}°")


def countdown_text(start: pd.Timestamp, end: pd.Timestamp, now: pd.Timestamp) -> str:
    """Return the live countdown message for a pass relative to ``now``."""
    def hms(delta: pd.Timedelta) -> str:
        s = int(delta.total_seconds())
        return f"{s // 3600:02d}:{s % 3600 // 60:02d}:{s % 60:02d}"

    if now < start:
        return f"Empieza en {hms(start - now)}"
    if now < end:
        s = int((end - now).total_seconds())
        return f"En curso · termina en {s // 60:02d}:{s % 60:02d}"
    return "Terminó"


def load_passes() -> pd.DataFrame:
    """Load unfinished passes (soonest first) with the satellite name."""
    return db.query(
        """SELECT p.*, s.name FROM passes p JOIN satellites s USING (norad_id)
           WHERE p.end_ts > now() ORDER BY p.start_ts, p.norad_id"""
    )


def load_track(row: pd.Series) -> pd.DataFrame:
    """Load the 10 s trajectory of a pass."""
    return db.query(
        """SELECT ts, azimuth, elevation FROM pass_track
           WHERE norad_id = %s AND kind = %s AND start_ts = %s ORDER BY ts""",
        (int(row["norad_id"]), row["kind"], row["start_ts"].to_pydatetime()),
    )


def load_current(norad_id: int) -> pd.Series | None:
    """Load the latest known position (ts <= now) of a satellite, or None."""
    df = db.query(
        """SELECT ts, azimuth, elevation, eclipsed FROM positions
           WHERE norad_id = %s AND ts <= now() ORDER BY ts DESC LIMIT 1""",
        (int(norad_id),),
    )
    return None if df.empty else df.iloc[0]


def load_satellite(norad_id: int) -> pd.Series | None:
    """Load the catalog row of a satellite, or None."""
    df = db.query("SELECT * FROM satellites WHERE norad_id = %s", (int(norad_id),))
    return None if df.empty else df.iloc[0]


def load_alt_km(norad_id: int) -> float | None:
    """Mean altitude from the latest TLE, or None."""
    df = db.query("SELECT mean_alt_km FROM tle WHERE norad_id = %s ORDER BY fetched_at DESC LIMIT 1",
                  (int(norad_id),))
    return None if df.empty else float(df["mean_alt_km"].iloc[0])


def build_facts(row: pd.Series, sat: pd.Series | None, alt_km: float | None) -> ui.Tag:
    """Ek's tips for the selected pass: how high to look (in fists) and how far the signal drifts."""
    n = insights.fists(row["max_el"])
    cards = [fact("ek", f"{n} puño{'s' if n > 1 else ''}",
                  f"Así de alto llega ({row['max_el']:.0f}°): con el brazo extendido, cada puño cerrado "
                  "cubre unos 10° del cielo. Cuenta puños desde el horizonte y ahí lo encuentras.")]
    if sat is not None and pd.notna(sat["downlink_mhz"]) and alt_km:
        khz = insights.doppler_max_khz(float(sat["downlink_mhz"]), alt_km)
        cards.append(fact("ek", f"±{khz:.1f} kHz",
                          f"se corre la señal de {float(sat['downlink_mhz']):.3f} MHz por efecto Doppler: el satélite "
                          f"viaja a {insights.orbital_speed_km_s(alt_km):.1f} km/s. Sintoniza un poco arriba al "
                          "inicio y baja poco a poco."))
    return ui.div(*cards, class_="fact-row")


def effective_track(row: pd.Series, track: pd.DataFrame) -> tuple[pd.DataFrame, bool]:
    """Return (track, approximate); falls back to the 3 points stored in ``passes``."""
    if not track.empty:
        return track, False
    approx = pd.DataFrame({
        "ts": [row["start_ts"], row["max_ts"], row["end_ts"]],
        "azimuth": [row["start_az"], row["max_az"], row["end_az"]],
        "elevation": [0.0, row["max_el"], 0.0],
    })
    return approx, True


def empty_figure(message: str) -> go.Figure:
    """Return a blank themed figure carrying a friendly message."""
    fig = go.Figure(layout=config.plotly_layout(
        xaxis={"visible": False}, yaxis={"visible": False},
        annotations=[{"text": message, "showarrow": False,
                      "font": {"color": config.COLORS["text_muted"], "size": 14}}]))
    return fig


def build_sky_figure(row: pd.Series, track: pd.DataFrame, current: pd.Series | None,
                     in_progress: bool) -> go.Figure:
    """Build the observer-centered polar plot (zenith at the center)."""
    track, approx = effective_track(row, track)
    color = config.ACTIVITY_COLORS[row["kind"]]
    text = config.COLORS["text"]
    r = 90 - track["elevation"]
    first, last = track.iloc[0], track.iloc[-1]
    peak = track.loc[track["elevation"].idxmax()]

    fig = go.Figure()
    fig.add_trace(go.Scatterpolar(
        theta=track["azimuth"], r=r, mode="lines", name="Trayectoria",
        line={"color": color, "width": 2}, showlegend=False,
        customdata=track["elevation"],
        hovertemplate="Azimut %{theta:.0f}°<br>Elevación %{customdata:.0f}°<extra></extra>"))
    for point, label, symbol in ((first, "Entra", "circle"), (last, "Sale", "triangle-up")):
        fig.add_trace(go.Scatterpolar(
            theta=[point["azimuth"]], r=[90 - point["elevation"]], mode="markers+text",
            text=[label], textposition="top center", textfont={"color": text, "size": 12},
            marker={"symbol": symbol, "size": 11, "color": color,
                    "line": {"color": text, "width": 1}},
            showlegend=False, name=label,
            hovertemplate=f"{label}: azimut %{{theta:.0f}}°<extra></extra>"))
    fig.add_trace(go.Scatterpolar(
        theta=[peak["azimuth"]], r=[90 - peak["elevation"]], mode="markers+text",
        text=[f"Máx {peak['elevation']:.0f}°"], textposition="bottom center",
        textfont={"color": text, "size": 12},
        marker={"symbol": "diamond", "size": 10, "color": color, "line": {"color": text, "width": 1}},
        showlegend=False, name="Máxima",
        hovertemplate="Máxima: %{theta:.0f}°<extra></extra>"))
    if in_progress and current is not None:
        fig.add_trace(go.Scatterpolar(
            theta=[current["azimuth"]], r=[90 - current["elevation"]], mode="markers+text",
            text=["Ahora"], textposition="middle right", textfont={"color": text, "size": 12},
            marker={"size": 13, "color": config.COLORS["accent"], "line": {"color": text, "width": 1}},
            showlegend=False, name="Ahora",
            hovertemplate="Ahora: azimut %{theta:.0f}°<extra></extra>"))

    axis_font = {"color": config.COLORS["text_muted"], "family": config.FONT_DATA}
    grid = {"gridcolor": config.COLORS["border"], "linecolor": config.COLORS["border"]}
    fig.update_layout(**config.plotly_layout(
        margin={"l": 40, "r": 40, "t": 40, "b": 40},
        polar={
            "bgcolor": config.COLORS["surface"],
            "angularaxis": {**grid, "direction": "clockwise", "rotation": 90,
                            "tickmode": "array", "tickvals": list(COMPASS_8),
                            "ticktext": list(COMPASS_8.values()), "tickfont": axis_font},
            # Tick labels hidden: on any angle they collide with some track; the caption explains rings.
            "radialaxis": {**grid, "range": [0, 90], "tickmode": "array",
                           "tickvals": [30, 60], "showticklabels": False},
        }))
    if approx:
        fig.add_annotation(text=TRACK_NOTE, xref="paper", yref="paper", x=0.5, y=-0.08,
                           showarrow=False, font={"color": config.COLORS["text_muted"], "size": 11})
    return fig


def build_elevation_figure(row: pd.Series, track: pd.DataFrame, now: pd.Timestamp,
                           in_progress: bool) -> go.Figure:
    """Build the elevation-vs-local-time line chart with the max point and 'ahora' line."""
    track, _ = effective_track(row, track)
    color = config.ACTIVITY_COLORS[row["kind"]]
    # Naive local times keep Plotly from re-converting to UTC.
    x = db.to_local(track["ts"]).dt.tz_localize(None)
    peak = track["elevation"].idxmax()
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=x, y=track["elevation"], mode="lines", line={"color": color, "width": 2},
        showlegend=False, hovertemplate="%{x|%H:%M:%S}<br>Elevación %{y:.0f}°<extra></extra>"))
    fig.add_trace(go.Scatter(
        x=[x[peak]], y=[track["elevation"][peak]], mode="markers+text",
        text=[f"Máx {track['elevation'][peak]:.0f}°"], textposition="top center",
        textfont={"color": config.COLORS["text"], "size": 12},
        marker={"size": 10, "color": color, "line": {"color": config.COLORS["text"], "width": 1}},
        showlegend=False, hovertemplate="Máxima %{y:.0f}° a las %{x|%H:%M:%S}<extra></extra>"))
    if in_progress:
        now_local = now.tz_convert(config.TIMEZONE).tz_localize(None)
        fig.add_trace(go.Scatter(
            x=[now_local, now_local], y=[0, 90], mode="lines+text",
            text=["", "ahora"], textposition="middle left",
            textfont={"color": config.COLORS["text_muted"], "size": 12},
            line={"color": config.COLORS["accent"], "width": 1.5, "dash": "dot"},
            showlegend=False, hoverinfo="skip"))
    fig.update_layout(**config.plotly_layout(
        yaxis={**config.plotly_layout()["yaxis"], "range": [0, 90], "title": "Elevación (°)"},
        xaxis={**config.plotly_layout()["xaxis"], "tickformat": "%H:%M", "title": "Hora local"}))
    return fig


def _line(label: str, value: str) -> ui.Tag:
    return ui.p(f"{label} ", ui.span(value, class_="data"), class_="mb-1")


def build_details(row: pd.Series, sat: pd.Series | None, current: pd.Series | None) -> ui.Tag:
    """Build the static (DB-driven) details card content for a pass."""
    items = [
        ui.h3(f"{row['name']} · {config.ACTIVITY_LABELS[row['kind']]}", class_="h5"),
        _line("Entra por", f"{compass(row['start_az'])} ({row['start_az']:.0f}°)"),
        _line("Máxima:", f"{row['max_el']:.0f}° al {compass(row['max_az'])} ({row['max_az']:.0f}°)"),
        _line("Sale por", f"{compass(row['end_az'])} ({row['end_az']:.0f}°)"),
        _line("Duración:", f"{row['duration_s'] / 60:.1f} min"),
    ]
    if row["kind"] == "radio":
        items += _radio_details(sat, current)
    else:
        items += _visual_details(row)
    return ui.div(*items)


def _radio_details(sat: pd.Series | None, current: pd.Series | None) -> list[ui.Tag]:
    if sat is None:
        return [ui.p("Sin datos de transmisor para este satélite.", class_="muted")]
    out = []
    if pd.notna(sat["downlink_mhz"]):
        out.append(_line("Escucha en", f"{sat['downlink_mhz']:.3f} MHz"))
    if pd.notna(sat["uplink_mhz"]):
        out.append(_line("Transmite en", f"{sat['uplink_mhz']:.3f} MHz"))
    tone = f" · tono {sat['ctcss_hz']:.1f} Hz" if pd.notna(sat["ctcss_hz"]) else ""
    if pd.notna(sat["mode"]):
        out.append(ui.p("Modo ", ui.span(f"{sat['mode']}{tone}", class_="data"), class_="mb-1"))
    if pd.notna(sat["level"]):
        out.append(ui.p("Nivel básico" if sat["level"] == "basico" else "Nivel avanzado", class_="mb-1"))
    note = sat["status_note"]
    if pd.notna(note) and note:
        out.append(ui.p(note, class_="muted mb-1"))
        if note.startswith("Intermitente") and current is not None and pd.notna(current["eclipsed"]):
            out.append(ui.p(
                "Inferencia: en sombra, probablemente apagado." if current["eclipsed"]
                else "Inferencia: iluminado, probablemente operable.", class_="muted mb-1"))
    return out


def _visual_details(row: pd.Series) -> list[ui.Tag]:
    mag = row["mag"]
    brightness = (ui.span(f"magnitud {mag:+.1f}", class_="data") if pd.notna(mag)
                  else ui.span("brillo no disponible"))
    tip = ("Pasada corta: deja la cámara en trípode, ya apuntada, con 2–4 s de exposición."
           if row["duration_s"] < 180 else
           "Con trípode, prueba 10–20 s de exposición para registrar la estela.")
    return [
        ui.p("Brillo: ", brightness, class_="mb-1"),
        ui.p("Más negativo = más brillante; a simple vista se ve hasta ~4.", class_="muted mb-1"),
        ui.p(f"Fotografía: {tip}", class_="mb-1"),
    ]


@module.ui
def section_ui():
    return section(
        "preparate", 3, "Prepárate", "¿Hacia dónde apunto y cuánto dura?",
        ui.input_select("pass_select", "Elige un paso", choices={}, width="100%"),
        ui.layout_columns(
            ui.div(
                output_widget("sky_plot"),
                ui.tags.details(
                    ui.tags.summary("¿Cómo se lee?"),
                    ui.p("Vista del cielo desde la UPY: el centro es el cenit (90°), el borde es el "
                         "horizonte (0°) y los anillos marcan 60° y 30° de elevación.", class_="muted"),
                ),
                class_="card-panel",
            ),
            ui.div(
                ui.div(ui.output_ui("details"), ui.output_ui("countdown"), class_="card-panel"),
                ui.output_ui("facts"),
            ),
            col_widths=(7, 5),
        ),
        ui.div(output_widget("elev_plot"), class_="card-panel", style="margin-top: 1rem;"),
        narrator="ek", message="Elige una pasada y te digo hacia dónde mirar, a qué altura y cuánto tiempo tienes.",
    )


@module.server
def section_server(input, output, session, tick: reactive.Calc_):
    @reactive.calc
    def passes() -> pd.DataFrame:
        tick()
        return load_passes()

    @reactive.effect
    def _sync_choices():
        df = passes()
        if df.empty:
            ui.update_select("pass_select", choices={})
            return
        keys = [pass_key(r) for _, r in df.iterrows()]
        choices = {k: pass_label(r) for k, (_, r) in zip(keys, df.iterrows())}
        with reactive.isolate():
            current = input.pass_select()
        # Keep the user's choice across refreshes; otherwise default to the first (in-progress or next).
        ui.update_select("pass_select", choices=choices,
                         selected=current if current in choices else keys[0])

    @reactive.calc
    def selected() -> pd.Series | None:
        df = passes()
        key = input.pass_select()
        for _, r in df.iterrows():
            if pass_key(r) == key:
                return r
        return None

    @reactive.calc
    def track() -> pd.DataFrame:
        tick()
        row = selected()
        return pd.DataFrame() if row is None else load_track(row)

    @reactive.calc
    def current() -> pd.Series | None:
        tick()
        row = selected()
        return None if row is None else load_current(row["norad_id"])

    def is_live(row: pd.Series) -> bool:
        now = pd.Timestamp(tick())
        return row["start_ts"] <= now < row["end_ts"]

    @render_plotly
    def sky_plot():
        row = selected()
        if row is None:
            return empty_figure("No hay pasos próximos.")
        return build_sky_figure(row, track(), current(), is_live(row))

    @render_plotly
    def elev_plot():
        row = selected()
        if row is None:
            return empty_figure("No hay pasos próximos.")
        return build_elevation_figure(row, track(), pd.Timestamp(tick()), is_live(row))

    @render.ui
    def details():
        row = selected()
        if row is None:
            return ui.p("No hay pasos próximos. Vuelve en unos minutos.", class_="muted")
        sat = load_satellite(row["norad_id"]) if row["kind"] == "radio" else None
        return build_details(row, sat, current())

    @render.ui
    def facts():
        row = selected()
        if row is None:
            return ui.div()
        sat = load_satellite(row["norad_id"]) if row["kind"] == "radio" else None
        return build_facts(row, sat, load_alt_km(row["norad_id"]))

    @render.ui
    def countdown():
        reactive.invalidate_later(1)
        with reactive.isolate():
            row = selected()
        if row is None:
            return ui.div()
        now = pd.Timestamp(datetime.now(timezone.utc))
        return ui.p(countdown_text(row["start_ts"], row["end_ts"], now), class_="data",
                    style="font-size: 1.4rem; margin: .75rem 0 0;")
