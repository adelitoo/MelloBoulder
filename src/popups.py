"""Folium Popup builders for user boulders and MadBoulder todo entries."""
from __future__ import annotations

import folium

from .icons import popup_live_count_html


def user_boulder_popup(boulder: dict, mmid: int) -> tuple[folium.Popup, list[dict]]:
    """Popup for a boulder the user has climbed. Returns (popup, search_entries)."""
    search_entries: list[dict] = []
    lines_html = ""
    for line in boulder["lines"]:
        lines_html += (
            f'<div><a href="{line["link"]}" target="_blank">{line["name"]}</a></div>'
        )
        search_entries.append({
            "line": line["name"],
            "link": line["link"],
            "boulder": boulder["name"],
        })

    content = folium.Html(
        f'<p class="mm-popup-title">{boulder["name"]}</p>'
        f'{lines_html}'
        f'{popup_live_count_html(mmid)}',
        script=True,
    )
    return folium.Popup(content, max_width=700), search_entries


def todo_boulder_popup(entry: dict, sector_name: str, mmid: int) -> folium.Popup:
    """Popup for a MadBoulder todo entry (approximate location)."""
    content = folium.Html(
        f'<p class="mm-popup-title mm-popup-title-sm">{entry["name"]}</p>'
        f'<div class="mm-popup-meta">{entry["grade"]} &middot; {sector_name} <em>(approx.)</em></div>'
        f'<div class="mm-popup-link"><a href="{entry["video_url"]}" target="_blank">Beta video</a></div>'
        f'{popup_live_count_html(mmid)}',
        script=True,
    )
    return folium.Popup(content, max_width=700)
