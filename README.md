# MiraMonkeys — Val Masino bouldering map

Interactive map of bouldering sectors in Val Masino (Italy), published as a static
site at [miramonkeys.it](https://miramonkeys.it). Generated with [folium](https://python-visualization.github.io/folium/)
from curated data.

## Build

```bash
pip install -r requirements.txt
python build.py
```

Output: `index.html` at the repo root (served by GitHub Pages via `CNAME`).

## Project layout

```
├── build.py                 entry point (run this)
├── data/
│   ├── boulders.json        curated list of climbed boulders (sector → boulder → lines)
│   ├── madboulder.json      community boulders scraped from madboulder.org
│   └── sector_mapping.json  MadBoulder → boulders.json sector name mapping
├── src/                     Python modules
│   ├── config.py            constants (colors, map center, paths)
│   ├── data.py              loaders + centroids + MadBoulder merge
│   ├── icons.py             pin DivIcon factory (🪨 emoji + count badge)
│   ├── popups.py            folium Popup builders
│   └── builder.py           MapBuilder orchestrator
├── templates/               Jinja2 HTML fragments
│   ├── onboarding.html
│   ├── chat.html
│   ├── legend.html
│   ├── help_button.html
│   └── live_indicator.html
└── assets/                  served alongside index.html
    ├── css/overlays.css     overlay styles (search, chat, legend, pins, …)
    └── js/
        ├── search.js        top-left boulder/line/sector search
        ├── onboarding.js    first-visit modal (re-openable via "?" button)
        ├── live_counts.js   mocked per-pin climber counts (POC)
        └── chat.js          mocked climber chat (POC)
```

## Editing data

- **Add a sent boulder**: edit `data/boulders.json` — append a new entry under the
  relevant `sector_name`, with `coords` (from Google Maps) and `lines` (Instagram links).
- **Re-map a MadBoulder sector**: edit `data/sector_mapping.json`; set the value to
  a key present in `boulders.json`, or `null` to skip.

Re-run `python build.py` to regenerate `index.html`.

## How things connect

1. `build.py` → `src.data.load_all()` reads all three JSON files and merges MadBoulder
   entries into user sectors (dedupe by line name, skip unmapped sectors).
2. `MapBuilder.build()` creates a folium map, clusters markers, then appends overlay
   HTML fragments (rendered via Jinja2) and `<link>`/`<script>` tags pointing at
   `assets/`.
3. Per-build state (marker IDs, sector names, search index) is injected as
   `window.MMConfig = {...}` so JS files stay pure and cacheable.
