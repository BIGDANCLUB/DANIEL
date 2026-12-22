"""路線図（全体図）を実際の地理に合わせるためのデータを OpenStreetMap（Overpass API）から取得する。
  python tools/geo_base_fetch.py   → geo_raw/osm_base/{yamanote,rails,roads,water,parks}.json（取得済みはスキップ）
出典: © OpenStreetMap contributors（ODbL）
"""
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import geo_osm  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "geo_raw" / "osm_base"
BB = "(35.55,139.60,35.80,139.88)"   # 南,西,北,東
Q = {
    "yamanote": '[out:json][timeout:120];relation(1972920);way(r);out tags geom;',
    "rails": f'[out:json][timeout:240];way["railway"~"^(rail|subway|light_rail|monorail)$"]["service"!~"."]{BB};out tags geom;',
    "roads": f'[out:json][timeout:240];way["highway"~"^(motorway|trunk|primary|secondary)$"]{BB};out tags geom;',
    "water": f'[out:json][timeout:240];(way["natural"="coastline"]{BB};wr["natural"="water"]{BB};wr["waterway"="riverbank"]{BB};);out tags geom;',
    "parks": f'[out:json][timeout:240];(wr["leisure"~"^(park|garden)$"]{BB};wr["landuse"~"^(forest|cemetery|religious)$"]{BB};wr["natural"="wood"]{BB};);out tags geom;',
}


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    OUT.mkdir(parents=True, exist_ok=True)
    for key, q in Q.items():
        dest = OUT / f"{key}.json"
        if dest.exists():
            print(key, "取得済み", f"{dest.stat().st_size / 1e6:.1f}MB")
            continue
        r = geo_osm.query(q)
        dest.write_text(json.dumps(r["elements"], ensure_ascii=False), encoding="utf-8")
        print(key, len(r["elements"]), "件", f"{dest.stat().st_size / 1e6:.1f}MB", flush=True)
        time.sleep(5)


if __name__ == "__main__":
    main()
