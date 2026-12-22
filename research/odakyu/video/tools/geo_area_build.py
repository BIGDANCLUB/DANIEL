"""geo_raw/osm_area/<slug>.json（OpenStreetMap）から、駅周辺の地面の情報を作る。

  python tools/geo_area_build.py   → graphics/geo/<slug>_ground.json
中身: roads（道路の中心線と種別・車線数）、parks・water（面）、platforms（ホーム）、rail_area（鉄道用地）、trees（樹木の位置）
座標: 駅を原点にしたメートル。x = 東、y = 北。
"""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from geo_write import chains, local_xy  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "geo_raw" / "osm_area"
GEO = ROOT / "graphics" / "geo"
WIDTH = {"motorway": 16, "trunk": 16, "primary": 14, "secondary": 11, "tertiary": 8, "unclassified": 6, "residential": 5,
         "service": 3.5, "living_street": 4, "pedestrian": 5, "footway": 2, "path": 1.5, "steps": 2, "cycleway": 2}


def rings(e, st):
    if e["type"] == "way":
        g = [local_xy(p["lat"], p["lon"], st) for p in e.get("geometry", [])]
        return [g] if len(g) >= 4 and g[0] == g[-1] else []
    segs = [[local_xy(p["lat"], p["lon"], st) for p in m["geometry"]] for m in e.get("members", []) if m.get("role") in ("outer", "") and m.get("geometry")]
    return [c for c in chains(segs) if len(c) >= 4 and math.dist(c[0], c[-1]) < 1.0]


def rnd(pts):
    return [[round(x, 1), round(y, 1)] for x, y in pts]


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    src = (ROOT / "graphics" / "stations.js").read_text(encoding="utf-8")
    sts = {s["slug"]: s for s in json.loads(src[src.index("["):src.rindex("]") + 1])}
    for f in sorted(RAW.glob("*.json")):
        st = sts[f.stem]
        out = {"station": st["name"], "sources": ["道路・公園・ホーム：© OpenStreetMap contributors"],
               "roads": [], "parks": [], "water": [], "platforms": [], "rail_area": [], "trees": []}
        for e in json.loads(f.read_text(encoding="utf-8")):
            t = e.get("tags", {})
            if e["type"] == "node":
                if t.get("natural") == "tree":
                    out["trees"].append([round(v, 1) for v in local_xy(e["lat"], e["lon"], st)])
                continue
            if e["type"] == "way" and "highway" in t and t.get("area") != "yes":
                cls = t["highway"].replace("_link", "")
                if cls in ("construction", "proposed", "platform", "elevator", "corridor") or cls not in WIDTH:
                    continue
                try:
                    lanes = int(t.get("lanes", "0"))
                except ValueError:
                    lanes = 0
                try:
                    layer = int(float(t.get("layer", "0")))
                except ValueError:
                    layer = 0
                level = -1 if (t.get("tunnel") not in (None, "no") or layer < 0) else (1 if (t.get("bridge") not in (None, "no") or layer > 0) else 0)
                w = max(WIDTH[cls], lanes * 3.2) if lanes else WIDTH[cls]
                out["roads"].append({"cls": cls, "name": t.get("name", ""), "width": round(w, 1), "level": level, "oneway": t.get("oneway") == "yes",
                                     "pts": rnd(local_xy(p["lat"], p["lon"], st) for p in e["geometry"])})
                continue
            key = ("platforms" if t.get("railway") == "platform" or t.get("public_transport") == "platform" else
                   "parks" if t.get("leisure") in ("park", "garden", "pitch") or t.get("natural") == "wood" or t.get("landuse") in ("grass", "religious", "cemetery") else
                   "water" if t.get("natural") == "water" or "waterway" in t else
                   "rail_area" if t.get("landuse") == "railway" else None)
            if not key:
                continue
            rs = rings(e, st)
            if key == "platforms" and not rs and e["type"] == "way":
                out[key].append({"name": t.get("name", ""), "ref": t.get("ref", ""), "line": rnd(local_xy(p["lat"], p["lon"], st) for p in e["geometry"])})
            for r in rs:
                out[key].append({"name": t.get("name", ""), **({"ref": t.get("ref", "")} if key == "platforms" else {}), "ring": rnd(r)})
        (GEO / f"{f.stem}_ground.json").write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        print(st["name"], {k: len(v) for k, v in out.items() if isinstance(v, list) and k != "sources"}, f"{(GEO / (f.stem + '_ground.json')).stat().st_size / 1e6:.2f}MB")


if __name__ == "__main__":
    main()
