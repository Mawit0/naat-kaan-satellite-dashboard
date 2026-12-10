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
ROLES = {"xook": "tu guía de radio", "ek": "tu guía de observación", "luum": "tu guía de mecánica orbital"}


def fact(narrator: str, big: ui.TagChild, text: ui.TagChild) -> ui.Tag:
    """A mascot's data-driven fact: a big number and one sentence that explains it."""
    name, img = NARRATORS[narrator]
    return ui.div(
        ui.img(src=img, alt="", class_="fact-avatar"),
        ui.div(
            ui.span(f"Dato de {name}", class_="fact-kicker"),
            ui.div(big, class_="fact-big"),
            ui.p(text, class_="fact-text"),
        ),
        class_="fact",
    )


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
        # The scene: the mascot (animated SVG) on its starfield, speaking the section's takeaway.
        ui.div(
            ui.img(src=img, alt="", class_="narrator-avatar"),
            ui.div(ui.span(f"{name} · {ROLES[narrator]}", class_="narrator-name"),
                   ui.div(message, class_="narrator-msg")),
            class_=f"narrator scene scene-{narrator}",
        ) if message else "",
        *children,
        id=anchor,
        class_="panel-section",
    )
