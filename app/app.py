"""Satellite observation panel for the UPY Radio Astronomy and Satellite Observation Club."""

from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
from shiny import App, reactive, render, ui

import config
import db
from sections import learn, now, prepare, windows

NAV = [("ahora", "Ahora"), ("ventanas", "Ventanas"), ("preparate", "Prepárate"), ("aprende", "Aprende")]
FONTS_URL = (
    "https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700"
    "&family=JetBrains+Mono:wght@400;600&display=swap"
)

app_ui = ui.page_fluid(
    ui.head_content(
        ui.tags.title("Observación Satelital · Club de Radioastronomía UPY"),
        ui.tags.link(rel="icon", type="image/svg+xml", href="favicon.svg"),
        ui.tags.meta(name="description", content="Pasos de satélites sobre la UPY para radio y fotografía, actualizados cada minuto."),
        ui.tags.link(rel="stylesheet", href=FONTS_URL),
        ui.tags.link(rel="stylesheet", href="styles.css"),
    ),
    ui.tags.header(
        ui.div(ui.span("◉", class_="brand-mark", aria_hidden="true"), "Club de Radioastronomía UPY", class_="brand"),
        ui.tags.nav(*[ui.a(label, href=f"#{anchor}") for anchor, label in NAV], aria_label="Secciones"),
        class_="topbar",
    ),
    ui.div(
        ui.h1("El cielo sobre la UPY cambia cada minuto."),
        ui.p("Qué hay arriba, cuándo aprovecharlo y cómo prepararte.", class_="hero-sub"),
        ui.output_ui("freshness"),
        class_="hero",
    ),
    now.section_ui("now"),
    windows.section_ui("windows"),
    prepare.section_ui("prepare"),
    learn.section_ui("learn"),
    ui.tags.footer(
        "Datos: N2YO.com (predicciones y posiciones) · Estado de transmisores: SatNOGS · "
        "Observador: UPY, Ucú, Yucatán (21.03° N, 89.75° O)",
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
        return ui.span(("⚠ Datos atrasados · " if stale else "● ") + label,
                       class_="freshness stale" if stale else "freshness")

    now.section_server("now", tick=tick)
    windows.section_server("windows", tick=tick)
    prepare.section_server("prepare", tick=tick)
    learn.section_server("learn", tick=tick)


app = App(app_ui, server, static_assets=Path(__file__).parent / "www")
