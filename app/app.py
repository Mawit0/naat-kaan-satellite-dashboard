"""Satellite observation panel for the UPY Radio Astronomy and Satellite Observation Club."""

from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
from shiny import App, reactive, render, ui

import config
import db
from glyphs import glyph
from sections import globe, learn, now, prepare, windows

NAV = [("ahora", "Ahora"), ("ventanas", "Ventanas"), ("preparate", "Prepárate"), ("aprende", "Aprende")]
FONTS_URL = (
    "https://fonts.googleapis.com/css2?family=Syne:wght@700;800&family=Space+Grotesk:wght@400;500;700"
    "&family=JetBrains+Mono:wght@400;600&family=Michroma&display=swap"
)

app_ui = ui.page_fluid(
    # Refreshes ease in (www/motion.js) instead of dimming every output for a second.
    ui.busy_indicators.use(spinners=False, pulse=False, fade=False),
    ui.head_content(
        ui.tags.title("UPY STAR · Observatorio satelital del Club de Radioastronomía UPY"),
        ui.tags.link(rel="icon", type="image/svg+xml", href="favicon.svg"),
        ui.tags.meta(name="description", content="Pasos de satélites sobre la UPY para radio y fotografía, actualizados cada minuto."),
        ui.tags.link(rel="stylesheet", href=FONTS_URL),
        ui.tags.link(rel="stylesheet", href=f"styles.css?v={config.ASSET_V}"),
        ui.tags.script(src="https://cdn.jsdelivr.net/npm/d3@7"),
        ui.tags.script(src="https://cdn.jsdelivr.net/npm/topojson-client@3"),
        *[ui.tags.script(src=f"{f}?v={config.ASSET_V}", defer=True) for f in ("starfield.js", "globe.js", "intro.js", "tour.js", "motion.js")],
    ),
    ui.tags.header(
        ui.a(
            ui.img(src="img/logo-caracol.svg", alt="", class_="brand-logo"),
            ui.div(ui.span("UPY STAR", class_="brand-word"),
                   ui.span("Observatorio satelital · Club de Radioastronomía UPY", class_="brand-sub")),
            href="#", class_="brand",
        ),
        ui.tags.nav(*[ui.a(label, href=f"#{anchor}") for anchor, label in NAV], aria_label="Secciones"),
        ui.div(
            ui.tags.button("Repetir tour", type="button", class_="btn-ghost", id="tour-replay"),
            ui.output_ui("freshness", inline=True),
            class_="topbar-tools",
        ),
        class_="topbar",
    ),
    ui.div(
        ui.div(
            ui.span("UPY STAR · Observatorio satelital", class_="hero-kicker"),
            ui.h1("El cielo sobre la UPY cambia cada minuto."),
            ui.p("Seis satélites del club, sus órbitas reales y el alcance de la UPY, en vivo. "
                 "Arrastra el globo para girarlo.", class_="hero-sub"),
            class_="hero-text",
        ),
        globe.section_ui("globe"),
        ui.span("Desliza para explorar ↓", class_="scroll-cue", aria_hidden="true"),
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
            "Datos: N2YO.com (predicciones y posiciones) · Estado de transmisores: SatNOGS · "
            "Observador: UPY, Ucú, Yucatán (21.03° N, 89.75° O)",
            ui.br(),
            "El logo evoca El Caracol de Chichén Itzá, observatorio maya.",
        ),
        class_="footer",
    ),
    class_="app",
)


def server(input, output, session):
    @reactive.calc
    def tick() -> datetime:
        """Fire every REFRESH_S seconds; every section depends on it."""
        reactive.invalidate_later(config.REFRESH_S)
        return datetime.now(timezone.utc)

    @render.ui
    def freshness():
        last = db.query("SELECT max(called_at) AS last FROM api_log")["last"].iloc[0]
        if pd.isna(last):
            return ui.span("Sin datos todavía", class_="freshness stale")
        age_s = int((tick() - last).total_seconds())
        stale = age_s > 2 * config.REFRESH_S
        local = pd.Timestamp(last).tz_convert(config.TIMEZONE).strftime("%H:%M:%S")
        label = f"Datos de las {local} · hace {age_s} s"
        if stale:
            return ui.span(glyph("stale", f"Atrasado · {label}"), class_="freshness stale")
        return ui.span(glyph("live", f"En vivo · {local}"), class_="freshness", title=label)

    globe.section_server("globe", tick=tick)
    now.section_server("now", tick=tick)
    windows.section_server("windows", tick=tick)
    prepare.section_server("prepare", tick=tick)
    learn.section_server("learn", tick=tick)


app = App(app_ui, server, static_assets=Path(__file__).parent / "www")
