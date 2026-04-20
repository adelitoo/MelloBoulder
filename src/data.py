"""Data loading, centroid computation, and MadBoulder merge logic."""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class MergeResult:
    """Outcome of merging MadBoulder entries into user sectors."""
    todo_by_sector: dict[str, list[dict]] = field(default_factory=dict)
    skipped_no_sector: list[dict] = field(default_factory=list)
    skipped_duplicate: list[dict] = field(default_factory=list)

    @property
    def merged_count(self) -> int:
        return sum(len(v) for v in self.todo_by_sector.values())

    def log(self, total: int) -> None:
        print(f"MadBoulder: {total} entries total")
        print(f"  merged into map: {self.merged_count}")
        print(f"  skipped (no sector coords): {len(self.skipped_no_sector)}")
        print(f"  skipped (duplicate of existing send): {len(self.skipped_duplicate)}")


@dataclass
class MapData:
    sectors: list[dict]
    madboulder: list[dict]
    sector_mapping: dict[str, str | None]
    centroids: dict[str, tuple[float, float]]
    merge: MergeResult


def _load_json(path: Path):
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def load_all(data_dir: Path) -> MapData:
    sectors       = _load_json(data_dir / "boulders.json")
    madboulder    = _load_json(data_dir / "madboulder.json")
    sector_map    = _load_json(data_dir / "sector_mapping.json")

    centroids = {s["sector_name"]: _sector_centroid(s) for s in sectors}
    existing  = _collect_existing_line_names(sectors)
    merge     = _merge_madboulder(madboulder, sector_map, existing)

    return MapData(
        sectors=sectors,
        madboulder=madboulder,
        sector_mapping=sector_map,
        centroids=centroids,
        merge=merge,
    )


def _sector_centroid(sector: dict) -> tuple[float, float]:
    coords = [b["coords"] for b in sector["boulders"]]
    lat = sum(c[0] for c in coords) / len(coords)
    lon = sum(c[1] for c in coords) / len(coords)
    return (lat, lon)


def _collect_existing_line_names(sectors: list[dict]) -> dict[str, set[str]]:
    """Lowercased, grade-stripped line names per sector — used for dedup."""
    out: dict[str, set[str]] = {}
    for sector in sectors:
        names: set[str] = set()
        for boulder in sector["boulders"]:
            for line in boulder["lines"]:
                parts = line["name"].lower().split()
                has_grade_tail = parts and parts[-1][:1].isdigit()
                key = " ".join(parts[:-1]) if has_grade_tail else " ".join(parts)
                names.add(key.strip())
        out[sector["sector_name"]] = names
    return out


def _merge_madboulder(
    entries: list[dict],
    mapping: dict[str, str | None],
    existing: dict[str, set[str]],
) -> MergeResult:
    result = MergeResult()
    for entry in entries:
        target = mapping.get(entry["sector"])
        if target is None:
            result.skipped_no_sector.append(entry)
            continue
        if entry["name"].lower().strip() in existing.get(target, set()):
            result.skipped_duplicate.append(entry)
            continue
        result.todo_by_sector.setdefault(target, []).append(entry)
    return result
