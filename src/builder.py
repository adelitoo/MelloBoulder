"""Map builder: orchestrates folium map rendering and overlay assembly."""
from __future__ import annotations

import json
import math
from dataclasses import dataclass
from pathlib import Path

import folium
from folium.plugins import LocateControl, MarkerCluster
from jinja2 import Environment, FileSystemLoader, StrictUndefined

from . import config
from .data import MapData
from .icons import make_div_icon
from .popups import todo_boulder_popup, user_boulder_popup


@dataclass
class BuildResult:
    html: str
    marker_ids: list[int]
    search_entries: list[dict]


class MapBuilder:
    """Builds the final HTML document: folium map + overlays (search, chat, …)."""

    def __init__(
        self,
        data: MapData,
        templates_dir: Path = config.TEMPLATES_DIR,
        assets_dir: Path = config.ASSETS_DIR,
    ) -> None:
        self.data = data
        self.templates_dir = templates_dir
        self.assets_dir = assets_dir
        self._mmid = 0
        self._marker_ids: list[int] = []
        self._search_entries: list[dict] = []
        self._jinja = Environment(
            loader=FileSystemLoader(str(templates_dir)),
            undefined=StrictUndefined,
            autoescape=False,
        )

    # ---------- public ----------

    def build(self) -> BuildResult:
        fmap = self._create_folium_map()
        cluster = MarkerCluster(options=config.CLUSTER_OPTIONS)

        self._add_user_markers(cluster)
        self._add_todo_markers(cluster)

        cluster.add_to(fmap)
        LocateControl(auto_start=False).add_to(fmap)
        fmap.get_root().html.add_child(
            folium.Element(f"<title>{config.PAGE_TITLE}</title>")
        )

        map_html = fmap.get_root().render()
        final_html = self._inject_overlays(map_html)
        return BuildResult(
            html=final_html,
            marker_ids=self._marker_ids,
            search_entries=self._search_entries,
        )

    # ---------- internal ----------

    def _next_mmid(self) -> int:
        self._mmid += 1
        self._marker_ids.append(self._mmid)
        return self._mmid

    def _create_folium_map(self) -> folium.Map:
        return folium.Map(
            location=list(config.MAP_CENTER),
            tiles=config.TILE_URL,
            attr=config.TILE_ATTR,
            zoom_start=config.MAP_ZOOM,
            min_zoom=config.MAP_ZOOM_MIN,
            max_zoom=config.MAP_ZOOM_MAX,
            control_scale=True,
        )

    def _add_user_markers(self, cluster: MarkerCluster) -> None:
        for sector in self.data.sectors:
            sector_name = sector["sector_name"]
            for boulder in sector["boulders"]:
                mmid = self._next_mmid()
                popup, entries = user_boulder_popup(boulder, mmid)
                for e in entries:
                    e["sector"] = sector_name
                self._search_entries.extend(entries)

                folium.Marker(
                    location=boulder["coords"],
                    tooltip=boulder["name"],
                    icon=make_div_icon(config.SENT_COLOR, mmid),
                    popup=popup,
                ).add_to(cluster)

    def _add_todo_markers(self, cluster: MarkerCluster) -> None:
        for sector_name, entries in self.data.merge.todo_by_sector.items():
            cx, cy = self.data.centroids[sector_name]
            n = len(entries)
            for i, entry in enumerate(entries):
                mmid = self._next_mmid()
                lat, lon = self._jittered_location(cx, cy, i, n)
                label = f"{entry['name']} {entry['grade']}".strip()

                folium.Marker(
                    location=(lat, lon),
                    tooltip=label,
                    icon=make_div_icon(config.TODO_COLOR, mmid),
                    popup=todo_boulder_popup(entry, sector_name, mmid),
                ).add_to(cluster)

                self._search_entries.append({
                    "line": label,
                    "link": entry["video_url"],
                    "boulder": entry["name"],
                    "sector": sector_name,
                })

    @staticmethod
    def _jittered_location(cx: float, cy: float, i: int, n: int) -> tuple[float, float]:
        """Place todo markers on a small ring around the centroid to avoid stacking."""
        angle = 2 * math.pi * i / max(n, 1)
        r = config.JITTER_RADIUS_DEG * (0.5 + 0.5 * ((i % 6) / 5))
        return cx + r * math.cos(angle), cy + r * math.sin(angle)

    # ---------- overlay assembly ----------

    def _inject_overlays(self, map_html: str) -> str:
        overlays = self._render_overlays()
        return map_html.replace("</body>", overlays + "</body>")

    def _render_overlays(self) -> str:
        ctx = {
            "sent_color": config.SENT_COLOR,
            "todo_color": config.TODO_COLOR,
            "onboarding_key": f"miramonkeys-onboarded-{config.ONBOARDING_VERSION}",
        }
        fragments = [
            self._jinja.get_template("live_indicator.html").render(**ctx),
            self._jinja.get_template("help_button.html").render(**ctx),
            self._jinja.get_template("legend.html").render(**ctx),
            self._jinja.get_template("onboarding.html").render(**ctx),
            self._jinja.get_template("chat.html").render(**ctx),
            self._render_assets(),
            self._render_runtime_config(),
        ]
        return "\n".join(fragments)

    def _render_assets(self) -> str:
        """Link external CSS + JS. Paths are relative for file:// and GitHub Pages."""
        js_files = ["search.js", "onboarding.js", "live_counts.js", "chat.js"]
        links = ['<link rel="stylesheet" href="assets/css/overlays.css">']
        for name in js_files:
            links.append(f'<script defer src="assets/js/{name}"></script>')
        return "\n".join(links)

    def _render_runtime_config(self) -> str:
        """Embed per-build runtime config so JS files can stay static/cacheable."""
        cfg = {
            "sentColor": config.SENT_COLOR,
            "todoColor": config.TODO_COLOR,
            "onboardingKey": f"miramonkeys-onboarded-{config.ONBOARDING_VERSION}",
            "sectors": [s["sector_name"] for s in self.data.sectors],
            "markerIds": self._marker_ids,
            "searchEntries": self._search_entries,
        }
        return (
            '<script id="mm-config">'
            f'window.MMConfig = {json.dumps(cfg, ensure_ascii=False)};'
            '</script>'
        )
