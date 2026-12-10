"""Na'at Ka'an: satellite observation dashboard for the UPY Radio Astronomy and Satellite Observation Club."""

from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
from shiny import App, reactive, render, ui

import config
import db
from glyphs import glyph
from sections import globe, learn, now, prepare, windows

NAV = [("ahora", "Now"), ("ventanas", "Windows"), ("preparate", "Get ready"), ("aprende", "Learn")]
FONTS_URL = (
    "https://fonts.googleapis.com/css2?family=Syne:wght@700;800&family=Space+Grotesk:wght@400;500;700"
    "&family=JetBrains+Mono:wght@400;600&family=Michroma&display=swap"
)

app_ui = ui.page_fluid(
    # Refreshes ease in (www/motion.js) instead of dimming every output for a second.
    ui.busy_indicators.use(spinners=False, pulse=False, fade=False),
    ui.head_content(
        ui.tags.title("Na'at Ka'an · Satellite observatory · UPY Radio Astronomy Club"),
        ui.tags.link(rel="icon", type="image/svg+xml", href="favicon.svg"),
        ui.tags.meta(name="description", content="Satellite passes over the UPY for radio and photography, updated every minute."),
        ui.tags.link(rel="stylesheet", href=FONTS_URL),
        ui.tags.link(rel="stylesheet", href=f"styles.css?v={config.ASSET_V}"),
        ui.tags.script(src="https://cdn.jsdelivr.net/npm/d3@7"),
        ui.tags.script(src="https://cdn.jsdelivr.net/npm/topojson-client@3"),
        ui.tags.script(src="https://cdn.jsdelivr.net/npm/plotly.js-dist-min@4.1.1/plotly.min.js"),
        *[ui.tags.script(src=f"{f}?v={config.ASSET_V}", defer=True) for f in ("starfield.js", "globe.js", "intro.js", "tour.js", "motion.js")],
    ),
    ui.tags.header(
        ui.a(
            ui.img(src="img/logo-caracol.svg", alt="", class_="brand-logo"),
            ui.div(ui.span("NA'AT KA'AN", class_="brand-word"),
                   ui.span("Satellite observatory · UPY Radio Astronomy Club", class_="brand-sub")),
            href="#", class_="brand",
        ),
        ui.tags.nav(*[ui.a(label, href=f"#{anchor}") for anchor, label in NAV], aria_label="Sections"),
        ui.div(
            ui.tags.button("Replay tour", type="button", class_="btn-ghost", id="tour-replay"),
            ui.output_ui("freshness", inline=True),
            class_="topbar-tools",
        ),
        class_="topbar",
    ),
    ui.div(
        ui.div(
            ui.span("Na'at Ka'an · \"understanding the sky\" in Maya · UPY", class_="hero-kicker"),
            ui.h1("The sky over the UPY changes every minute."),
            ui.p("The six satellites the club studies, their real orbits and the UPY's reach, live. "
                 "Drag the globe to spin it.", class_="hero-sub"),
            class_="hero-text",
        ),
        globe.section_ui("globe"),
        ui.span("Scroll to explore ↓", class_="scroll-cue", aria_hidden="true"),
        class_="hero",
        id="inicio",
    ),
    now.section_ui("now"),
    windows.section_ui("windows"),
    prepare.section_ui("prepare"),
    learn.section_ui("learn"),
    ui.tags.footer(
        ui.img(src="img/logo-caracol.svg", alt="", class_="footer-logo"),
        ui.div(
            "Data: N2YO.com (predictions and positions) · Transmitter status: SatNOGS · "
            "Observer: UPY, Ucú, Yucatán (21.03° N, 89.75° W)",
            ui.br(),
            "The logo evokes El Caracol at Chichén Itzá, a Maya observatory.",
        ),
        class_="footer",
    ),
    class_="app",
)


def server(input, output, session):
    """Drive the freshness pill and share one 60 s refresh tick with every section."""
    @reactive.calc
    def tick() -> datetime:
        """Fire every REFRESH_S seconds; every section depends on it."""
        reactive.invalidate_later(config.REFRESH_S)
        return datetime.now(timezone.utc)

    @render.ui
    def freshness():
        last = db.query("SELECT max(called_at) AS last FROM api_log")["last"].iloc[0]
        if pd.isna(last):
            return ui.span("No data yet", class_="freshness stale")
        age_s = int((tick() - last).total_seconds())
        stale = age_s > 2 * config.REFRESH_S
        local = pd.Timestamp(last).tz_convert(config.TIMEZONE).strftime("%H:%M:%S")
        label = f"Data from {local} · {age_s} s ago"
        if stale:
            return ui.span(glyph("stale", f"Stale · {label}"), class_="freshness stale")
        return ui.span(glyph("live", f"Live · {local}"), class_="freshness", title=label)

    globe.section_server("globe", tick=tick)
    now.section_server("now", tick=tick)
    windows.section_server("windows", tick=tick)
    prepare.section_server("prepare", tick=tick)
    learn.section_server("learn", tick=tick)


app = App(app_ui, server, static_assets=Path(__file__).parent / "www")
