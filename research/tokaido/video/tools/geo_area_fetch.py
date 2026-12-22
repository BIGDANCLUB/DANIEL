"""9 駅の周辺の地面の情報（道路・公園・水面・ホーム）を OpenStreetMap（Overpass API）から取得する。
  python tools/geo_area_fetch.py   → geo_raw/osm_area/<slug>.json（取得済みはスキップ）
出典: © OpenStreetMap contributors（ODbL）
"""
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import geo_osm  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "geo_raw" / "osm_area"


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    src = (ROOT / "graphics" / "stations.js").read_text(encoding="utf-8")
    st = {s["name"]: s for s in json.loads(src[src.index("["):src.rindex("]") + 1])}
    OUT.mkdir(parents=True, exist_ok=True)
    for name in geo_osm.LANDMARKS:
        s = st[name]
        dest = OUT / f"{s['slug']}.json"
        if dest.exists():
            print(name, "取得済み")
            continue
        a = f"(around:950,{s['lat']},{s['lon']})"
        q = (f'[out:json][timeout:180];(way["highway"]{a};wr["leisure"~"^(park|garden|pitch)$"]{a};wr["natural"~"^(water|wood)$"]{a};'
             f'wr["waterway"]{a};wr["railway"="platform"]{a};wr["public_transport"="platform"]{a};wr["landuse"~"^(railway|grass|religious|cemetery)$"]{a};'
             f'node["natural"="tree"]{a};);out tags geom;')
        r = geo_osm.query(q)
        dest.write_text(json.dumps(r["elements"], ensure_ascii=False), encoding="utf-8")
        print(name, len(r["elements"]), "件", f"{dest.stat().st_size / 1e6:.1f}MB", flush=True)
        time.sleep(5)


if __name__ == "__main__":
    main()
