"""Dashboard sections, one Shiny module per narrative step."""

from shiny import ui

import config

# Mascot narrators: Xook (CubeSat, "to read/study"), Ek' (astronaut, "star"), Lu'um (planet, "earth").
# ?v= busts browser caches when the animated SVGs change.
NARRATORS = {
    "xook": ("Xook", f"img/xook.svg?v={config.ASSET_V}"),
    "ek": ("Ek'", f"img/ek.svg?v={config.ASSET_V}"),
    "luum": ("Lu'um", f"img/luum.svg?v={config.ASSET_V}"),
}


def fact(narrator: str, big: ui.TagChild, text: str, label: str) -> ui.Tag:
    """A mascot's fact as an instrument readout: short label + value; the sentence is the tooltip."""
    name, _ = NARRATORS[narrator]
    return ui.div(
        ui.span(label, class_="readout-label"),
        ui.div(big, class_="readout-value fact-big"),
        ui.span(f"{name}: {text}", class_="readout-tip"),
        class_="readout", tabindex="0",
    )


def readouts(*cards: ui.Tag) -> ui.Tag:
    """A row of instrument readouts."""
    return ui.div(*cards, class_="readout-row")


def section(anchor: str, number: int, title: str, question: str, *children,
            narrator: str = "xook", message: ui.TagChild = "") -> ui.Tag:
    """Wrap a section's content with the shared numbered header and its narrator.

    Args:
        anchor: HTML id used by the top navigation links and the tour.
        number: Position in the narrative (1-4).
        title: Short section name shown in the header.
        question: The member's question this section answers.
        narrator: Key of ``NARRATORS`` who speaks the section's takeaway.
        message: The takeaway sentence (usually a live text output).
    """
    name, img = NARRATORS[narrator]
    return ui.tags.section(
        ui.div(
            ui.span(f"{number:02d} · {title}", class_="section-number"),
            ui.h2(title),
            ui.p(question, class_="section-question"),
            class_="section-header",
        ),
        # Transmission line: the mascot (animated SVG) says the section's takeaway in one sentence.
        ui.div(
            ui.img(src=img, alt="", class_="narrator-avatar"),
            ui.span(f"{name.upper()} ›", class_="narrator-name"),
            ui.div(message, class_="narrator-msg"),
            class_=f"narrator scene-{narrator}",
        ) if message else "",
        *children,
        id=anchor,
        class_="panel-section",
    )


def plot(fig) -> ui.HTML:
    """Render a Plotly figure as plain HTML; plotly.js loads once from the CDN (app.py).

    shinywidgets' FigureWidget ships the whole plotly.js bundle (~5 MB) per chart over the
    websocket, which left the page blank behind the Cloudflare tunnel.
    """
    return ui.HTML(fig.to_html(full_html=False, include_plotlyjs=False, default_height=320,
                               config={"displayModeBar": False, "responsive": True}))
