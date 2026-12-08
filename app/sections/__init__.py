"""Dashboard sections, one Shiny module per narrative step."""

from shiny import ui


def section(anchor: str, number: int, title: str, question: str, *children) -> ui.Tag:
    """Wrap a section's content with the shared numbered header.

    Args:
        anchor: HTML id used by the top navigation links.
        number: Position in the narrative (1-4).
        title: Short section name shown in the header.
        question: The member's question this section answers.
    """
    return ui.tags.section(
        ui.div(
            ui.span(f"{number:02d}", class_="section-number"),
            ui.h2(title),
            ui.p(question, class_="section-question"),
            class_="section-header",
        ),
        *children,
        id=anchor,
        class_="panel-section",
    )
