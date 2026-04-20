"""Pin icon HTML and DivIcon factory.

Each marker gets a unique mmid (marker id) embedded in the HTML so that client-side
JS can mutate per-pin state (e.g., live climber counts) without re-rendering the map.
"""
from __future__ import annotations

import folium


def pin_html(bg_color: str, mmid: int, ring_color: str = "white") -> str:
    """Circular 🪨 pin with an empty count badge (populated by JS at runtime)."""
    return (
        f'<div class="mm-pin" data-mmid="{mmid}">'
        f'<div class="mm-pin-body" style="background:{bg_color};border-color:{ring_color};">🪨</div>'
        f'<span class="mm-count" data-mmid="{mmid}"></span>'
        f'</div>'
    )


def make_div_icon(color: str, mmid: int) -> folium.DivIcon:
    return folium.DivIcon(
        html=pin_html(color, mmid),
        icon_size=(30, 30),
        icon_anchor=(15, 15),
        popup_anchor=(0, -15),
    )


def popup_live_count_html(mmid: int) -> str:
    """Small block appended to every popup so the live-count system can fill it."""
    return (
        f'<div class="mm-popup-live">'
        f'<span class="mm-popup-dot"></span>'
        f'<b class="mm-popup-count" data-mmid="{mmid}">—</b> sul blocco adesso'
        f'</div>'
    )
