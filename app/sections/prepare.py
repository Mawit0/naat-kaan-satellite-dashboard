"""Section 3 · Get ready (#preparate): where to point and for how long."""

from datetime import datetime, timezone

import pandas as pd
import plotly.graph_objects as go
from shiny import module, reactive, render, ui
from shinywidgets import output_widget, render_plotly

import config
import db
import insights
from glyphs import glyph
from sections import section

COMPASS_16 = ["N", "NNE", "NE", "ENE", "E", "ESE", "SE", "SSE",
              "S", "SSW", "SW", "WSW", "W", "WNW", "NW", "NNW"]
COMPASS_8 = {0: "N", 45: "NE", 90: "E", 135: "SE", 180: "S", 225: "SW", 270: "W", 315: "NW"}
WEEKDAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
TRACK_NOTE = "Approximate track (3 points): the 10 s detail is not available yet."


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
        return f"Starts in {hms(start - now)}"
    if now < end:
        s = int((end - now).total_seconds())
        return f"In progress · ends in {s // 60:02d}:{s % 60:02d}"
    return "Ended"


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


def _stat(kicker: str, big: str, text: str, kind: str) -> ui.Tag:
    return ui.div(ui.span(kicker, class_="readout-label"), ui.div(big, class_="readout-value"),
                  ui.span(f"Ek': {text}", class_="readout-tip"), class_=f"readout is-{kind}", tabindex="0")


def build_stats(row: pd.Series, sat: pd.Series | None, alt_km: float | None) -> ui.Tag:
    """Ek's three answers for the selected pass: where to look, how high, and what you will get."""
    kind, n = row["kind"], insights.fists(row["max_el"])
    where = _stat("Where to look", f"{compass(row['start_az'])} {row['start_az']:.0f}° → {compass(row['end_az'])} {row['end_az']:.0f}°",
                  f"It rises in the {compass(row['start_az'])}, peaks in the {compass(row['max_az'])} "
                  f"and sets in the {compass(row['end_az'])}.", kind)
    high = _stat("How high", f"{row['max_el']:.0f}° ≈ {n} fist{'s' if n > 1 else ''}",
                 "With your arm stretched out, a closed fist covers about 10° of sky: count up from the horizon.", kind)
    if kind == "visual":
        mag = row["mag"]
        what = _stat("What you'll see", f"{mag:+.1f} mag" if pd.notna(mag) else "brightness n/a",
                     "More negative = brighter; the naked eye reaches about +4. "
                     f"Visible for {row['duration_s'] / 60:.0f} min.", kind)
    elif sat is not None and pd.notna(sat["downlink_mhz"]):
        f = float(sat["downlink_mhz"])
        drift = (f" Doppler shifts the signal by up to ±{insights.doppler_max_khz(f, alt_km):.1f} kHz: "
                 "tune a little high at the start and come down slowly.") if alt_km else ""
        what = _stat("What you'll hear", f"{f:.3f} MHz", f"Downlink frequency.{drift}", kind)
    else:
        what = _stat("What you'll hear", "—", "No transmitter data for this satellite.", kind)
    return ui.div(where, high, what, class_="readout-row")


def build_summary_bar(row: pd.Series) -> ui.Tag:
    """One-line pass card: who, when (start → peak → end), how high and how bright."""
    t = lambda ts: db.to_local(pd.Series([ts])).iloc[0].strftime("%H:%M")
    label = "visible pass" if row["kind"] == "visual" else "radio pass"
    extra = f" · {row['mag']:+.1f} mag" if row["kind"] == "visual" and pd.notna(row["mag"]) else ""
    return ui.div(
        glyph("visual" if row["kind"] == "visual" else "radio", "", f"is-{row['kind']}"),
        ui.div(ui.div(f"{row['name']} · {label} · {fmt_when(row['start_ts']).split(' · ')[0]}", class_="bar-title"),
               ui.div(f"{t(row['start_ts'])} → {t(row['max_ts'])} → {t(row['end_ts'])} · "
                      f"max {row['max_el']:.0f}°{extra}", class_="bar-sub data")),
    )


def build_best_pass(df: pd.DataFrame, now: pd.Timestamp) -> str:
    """Ek's headline: the highest pass in the next 24 h and where to stand."""
    soon = df[df["start_ts"] < now + pd.Timedelta(hours=24)]
    if soon.empty:
        return "Pick a pass and I'll tell you where to look, how high, and how much time you have."
    b = soon.loc[soon["max_el"].idxmax()]
    hhmm = db.to_local(pd.Series([b["start_ts"]])).iloc[0].strftime("%H:%M")
    return (f"Best pass in the next 24 h: {b['name']} at {hhmm}. It rises in the {compass(b['start_az'])}, "
            f"climbs to {b['max_el']:.0f}° and sets in the {compass(b['end_az'])}. "
            f"Be there 5 minutes early, facing {compass(b['start_az'])}.")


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
        hovertemplate="Azimuth %{theta:.0f}°<br>Elevation %{customdata:.0f}°<extra></extra>"))
    for point, label, symbol in ((first, "Rises", "circle"), (last, "Sets", "triangle-up")):
        fig.add_trace(go.Scatterpolar(
            theta=[point["azimuth"]], r=[90 - point["elevation"]], mode="markers+text",
            text=[label], textposition="top center", textfont={"color": text, "size": 12},
            marker={"symbol": symbol, "size": 11, "color": color,
                    "line": {"color": text, "width": 1}},
            showlegend=False, name=label,
            hovertemplate=f"{label}: azimut %{{theta:.0f}}°<extra></extra>"))
    fig.add_trace(go.Scatterpolar(
        theta=[peak["azimuth"]], r=[90 - peak["elevation"]], mode="markers+text",
        text=[f"Max {peak['elevation']:.0f}°"], textposition="bottom center",
        textfont={"color": text, "size": 12},
        marker={"symbol": "diamond", "size": 10, "color": color, "line": {"color": text, "width": 1}},
        showlegend=False, name="Peak",
        hovertemplate="Peak: %{theta:.0f}°<extra></extra>"))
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
        height=440, margin={"l": 40, "r": 40, "t": 30, "b": 30},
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


def _alpha(hex_color: str, a: float) -> str:
    """'#RRGGBB' → 'rgba(r,g,b,a)' for translucent fills."""
    r, g, b = (int(hex_color[i:i + 2], 16) for i in (1, 3, 5))
    return f"rgba({r},{g},{b},{a})"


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
        fill="tozeroy", fillcolor=_alpha(color, .16),
        showlegend=False, hovertemplate="%{x|%H:%M:%S}<br>Elevation %{y:.0f}°<extra></extra>"))
    fig.add_trace(go.Scatter(
        x=[x[peak]], y=[track["elevation"][peak]], mode="markers+text",
        text=[f"Max {track['elevation'][peak]:.0f}°"], textposition="top center",
        textfont={"color": config.COLORS["text"], "size": 12},
        marker={"size": 10, "color": color, "line": {"color": config.COLORS["text"], "width": 1}},
        showlegend=False, hovertemplate="Peak %{y:.0f}° at %{x|%H:%M:%S}<extra></extra>"))
    fig.add_hline(y=10, line={"color": config.COLORS["text_muted"], "width": 1, "dash": "dash"},
                  annotation_text="useful minimum 10°", annotation_position="top right",
                  annotation_font={"color": config.COLORS["text_muted"], "size": 11, "family": config.FONT_DATA})
    if in_progress:
        now_local = now.tz_convert(config.TIMEZONE).tz_localize(None)
        fig.add_trace(go.Scatter(
            x=[now_local, now_local], y=[0, 90], mode="lines+text",
            text=["", "now"], textposition="middle left",
            textfont={"color": config.COLORS["text_muted"], "size": 12},
            line={"color": config.COLORS["accent"], "width": 1.5, "dash": "dot"},
            showlegend=False, hoverinfo="skip"))
    fig.update_layout(**config.plotly_layout(
        height=440,
        yaxis={**config.plotly_layout()["yaxis"], "range": [0, 90], "title": "Elevation (°)"},
        xaxis={**config.plotly_layout()["xaxis"], "tickformat": "%H:%M", "title": "Local time"}))
    return fig


def _line(label: str, value: str) -> ui.Tag:
    return ui.p(f"{label} ", ui.span(value, class_="data"), class_="mb-1")


def build_details(row: pd.Series, sat: pd.Series | None, current: pd.Series | None) -> ui.Tag:
    """Build the static (DB-driven) details card content for a pass."""
    items = [
        ui.h3(f"{row['name']} · {config.ACTIVITY_LABELS[row['kind']]}", class_="h5"),
        _line("Rises in", f"{compass(row['start_az'])} ({row['start_az']:.0f}°)"),
        _line("Peak:", f"{row['max_el']:.0f}° in the {compass(row['max_az'])} ({row['max_az']:.0f}°)"),
        _line("Sets in", f"{compass(row['end_az'])} ({row['end_az']:.0f}°)"),
        _line("Duration:", f"{row['duration_s'] / 60:.1f} min"),
    ]
    if row["kind"] == "radio":
        items += _radio_details(sat, current)
    else:
        items += _visual_details(row)
    return ui.div(*items)


def _radio_details(sat: pd.Series | None, current: pd.Series | None) -> list[ui.Tag]:
    if sat is None:
        return [ui.p("No transmitter data for this satellite.", class_="muted")]
    out = []
    if pd.notna(sat["downlink_mhz"]):
        out.append(_line("Listen on", f"{sat['downlink_mhz']:.3f} MHz"))
    if pd.notna(sat["uplink_mhz"]):
        out.append(_line("Transmit on", f"{sat['uplink_mhz']:.3f} MHz"))
    tone = f" · tone {sat['ctcss_hz']:.1f} Hz" if pd.notna(sat["ctcss_hz"]) else ""
    if pd.notna(sat["mode"]):
        out.append(ui.p("Mode ", ui.span(f"{config.en(sat['mode'])}{tone}", class_="data"), class_="mb-1"))
    if pd.notna(sat["level"]):
        out.append(ui.p("Beginner level" if sat["level"] == "basico" else "Advanced level", class_="mb-1"))
    note = sat["status_note"]
    if pd.notna(note) and note:
        out.append(ui.p(config.en(note), class_="muted mb-1"))
        if note.startswith("Intermitente") and current is not None and pd.notna(current["eclipsed"]):
            out.append(ui.p(
                "Inference: in shadow, probably off." if current["eclipsed"]
                else "Inference: sunlit, probably operating.", class_="muted mb-1"))
    return out


def _visual_details(row: pd.Series) -> list[ui.Tag]:
    mag = row["mag"]
    brightness = (ui.span(f"magnitude {mag:+.1f}", class_="data") if pd.notna(mag)
                  else ui.span("brightness not available"))
    tip = ("Short pass: set the camera on a tripod, already aimed, with a 2–4 s exposure."
           if row["duration_s"] < 180 else
           "On a tripod, try a 10–20 s exposure to capture the trail.")
    return [
        ui.p("Brightness: ", brightness, class_="mb-1"),
        ui.p("More negative = brighter; the naked eye reaches about +4.", class_="muted mb-1"),
        ui.p(f"Photography: {tip}", class_="mb-1"),
    ]


@module.ui
def section_ui():
    """Section layout: narrator, hero chart and readouts."""
    return section(
        "preparate", 3, "Get ready", "Where do I look, and with what?",
        ui.input_select("pass_select", "Pick a pass", choices={}, width="420px"),
        ui.div(ui.output_ui("summary_bar"), ui.output_ui("countdown"), class_="card-panel pass-bar"),
        ui.output_ui("stats"),
        ui.layout_columns(
            ui.div(
                ui.h3("Your sky · seen from below", class_="card-title"),
                ui.p("Center = straight overhead · edge = horizon · rings at 60° and 30°", class_="card-caption"),
                output_widget("sky_plot"),
                class_="card-panel hero-chart",
            ),
            ui.div(
                ui.h3("Elevation · minute by minute", class_="card-title"),
                ui.p("Above 10° it clears trees and buildings · above 45° is a great pass", class_="card-caption"),
                output_widget("elev_plot"),
                class_="card-panel hero-chart",
            ),
            col_widths={"sm": 12, "lg": (5, 7)}, class_="section-row",
        ),
        ui.tags.details(ui.tags.summary("Pass technical sheet"), ui.div(ui.output_ui("details"), class_="card-panel")),
        narrator="ek", message=ui.output_text("best", inline=True),
    )


@module.server
def section_server(input, output, session, tick: reactive.Calc_):
    """Render the section's outputs on every refresh ``tick``."""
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
            return empty_figure("No upcoming passes.")
        return build_sky_figure(row, track(), current(), is_live(row))

    @render_plotly
    def elev_plot():
        row = selected()
        if row is None:
            return empty_figure("No upcoming passes.")
        return build_elevation_figure(row, track(), pd.Timestamp(tick()), is_live(row))

    @render.ui
    def details():
        row = selected()
        if row is None:
            return ui.p("No upcoming passes. Check back in a few minutes.", class_="muted")
        sat = load_satellite(row["norad_id"]) if row["kind"] == "radio" else None
        return build_details(row, sat, current())

    @render.text
    def best():
        return build_best_pass(passes(), pd.Timestamp(tick()))

    @render.ui
    def summary_bar():
        row = selected()
        return ui.p("No upcoming passes.", class_="muted") if row is None else build_summary_bar(row)

    @render.ui
    def stats():
        row = selected()
        if row is None:
            return ui.div()
        sat = load_satellite(row["norad_id"]) if row["kind"] == "radio" else None
        return build_stats(row, sat, load_alt_km(row["norad_id"]))

    @render.ui
    def countdown():
        reactive.invalidate_later(1)
        with reactive.isolate():
            row = selected()
        if row is None:
            return ui.div()
        now = pd.Timestamp(datetime.now(timezone.utc))
        text = countdown_text(row["start_ts"], row["end_ts"], now)
        label, _, value = text.partition(" in ") if " in " in text else (text, "", "")
        return ui.div(ui.span(label.lower(), class_="countdown-label"),
                      ui.span(value or "", class_=f"countdown-value is-{row['kind']}"), class_="countdown")
