"""Build entry point: generates index.html from data + templates + assets.

    $ python build.py
"""
from __future__ import annotations

from src import config
from src.builder import MapBuilder
from src.data import load_all


def main() -> None:
    data = load_all(config.DATA_DIR)
    data.merge.log(total=len(data.madboulder))

    result = MapBuilder(data=data).build()

    config.OUTPUT_FILE.write_text(result.html, encoding="utf-8")
    print(f"✓ wrote {config.OUTPUT_FILE.relative_to(config.ROOT)} "
          f"({len(result.marker_ids)} markers, {len(result.search_entries)} searchable lines)")


if __name__ == "__main__":
    main()
