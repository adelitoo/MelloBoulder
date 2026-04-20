"""Central configuration: colors, map parameters, and paths."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

DATA_DIR      = ROOT / "data"
TEMPLATES_DIR = ROOT / "templates"
ASSETS_DIR    = ROOT / "assets"
OUTPUT_FILE   = ROOT / "index.html"

# Map
MAP_CENTER = (46.2276363923169, 9.635030700689214)
MAP_ZOOM   = 13
MAP_ZOOM_MIN = 11
MAP_ZOOM_MAX = 17

TILE_URL = "https://{s}.tile.opentopomap.org/{z}/{x}/{y}.png"
TILE_ATTR = (
    'Map data: &copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> '
    'contributors, <a href="http://viewfinderpanoramas.org">SRTM</a> | '
    'Style: &copy; <a href="https://opentopomap.org">OpenTopoMap</a> '
    '(<a href="https://creativecommons.org/licenses/by-sa/3.0/">CC-BY-SA</a>)'
)

# Pin colors
SENT_COLOR = "#E85D04"  # user's own sends
TODO_COLOR = "#6C757D"  # MadBoulder todo

# Marker placement for MadBoulder todo entries (sector centroid + jitter)
JITTER_RADIUS_DEG = 0.00025  # ~28m at this latitude

# Cluster behavior
CLUSTER_OPTIONS = {
    "showCoverageOnHover": False,
    "zoomToBoundsOnClick": True,
    "spiderfyOnMaxZoom": False,
    "disableClusteringAtZoom": 14,
}

PAGE_TITLE = "MiraMonkeys boulders"
ONBOARDING_VERSION = "v3"  # bump to re-show onboarding on next visit
