"""House glyph set (replaces emojis and color squares): one stroke style, drawn with orbits and horizons."""

from shiny import ui

_PATHS = {
    "lit": '<circle cx="12" cy="12" r="5.5" fill="currentColor"/><circle cx="12" cy="12" r="9" stroke-dasharray="1.5 3"/>',
    "shadow": '<circle cx="12" cy="12" r="5.5"/><path d="M12 6.5A5.5 5.5 0 0 1 12 17.5Z" fill="currentColor"/>',
    "above": '<path d="M3 17H21"/><path d="M6 17A6 6 0 0 1 18 17" stroke-dasharray="1.5 2.5"/>'
             '<circle cx="15.5" cy="11.5" r="2" fill="currentColor"/>',
    "below": '<path d="M3 9H21"/><path d="M6 9A6 6 0 0 0 18 9" stroke-dasharray="1.5 2.5"/><circle cx="9" cy="14" r="2"/>',
    "live": '<circle cx="12" cy="12" r="2" fill="currentColor"/>'
            '<path d="M7.8 7.8A6 6 0 0 0 7.8 16.2M16.2 7.8A6 6 0 0 1 16.2 16.2"/>',
    "stale": '<circle cx="12" cy="12" r="9"/><path d="M12 7V13M12 16.5V17"/>',
    "satellite": '<ellipse cx="12" cy="12" rx="10" ry="4.5" transform="rotate(-20 12 12)"/>'
                 '<circle cx="20.2" cy="8.4" r="2" fill="currentColor"/>',
    "radio": '<circle cx="12" cy="12" r="2"/><path d="M8.5 8.5a5 5 0 0 0 0 7M15.5 8.5a5 5 0 0 1 0 7'
             'M5.6 5.6a9 9 0 0 0 0 12.8M18.4 5.6a9 9 0 0 1 0 12.8"/>',
    "visual": '<path d="M3 12C6 7 18 7 21 12C18 17 6 17 3 12Z"/><circle cx="12" cy="12" r="3"/>',
    "inference": '<circle cx="12" cy="12" r="9" stroke-dasharray="2 3"/><path d="M8.5 12.5C10 10.5 14 14.5 15.5 12.5"/>',
}


def glyph(name: str, label: str = "", cls: str = "") -> ui.Tag:
    """Inline SVG glyph followed by an optional text label; color comes from CSS ``currentColor``."""
    svg = ('<svg class="glyph" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" '
           f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{_PATHS[name]}</svg>')
    return ui.span(ui.HTML(svg), label, class_=f"glyph-label {cls}".strip())
