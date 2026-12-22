"""geo_raw/osm_base/*.json（OpenStreetMap）から、路線図（全体図）用の地理データを作る。

  python tools/geo_base_build.py
出力: graphics/geo/tokyo_base.json（山手線の線形・鉄道・幹線道路・水面・公園・海岸線。メートル座標）
      graphics/geo/tokyo_water.png（水面マスク。白＝海・川・堀・池。1 画素 = 10m）
座標: ORIGIN を原点にしたメートル。x = 東、y = 北（three.js では (x, 高さ, −y)）。
"""
import json
import math
import sys
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
from geo_write import chains  # noqa: E402

RAW = ROOT / "geo_raw" / "osm_base"
GEO = ROOT / "graphics" / "geo"
ORIGIN = (139.735, 35.680)            # 経度, 緯度（山手線の環のほぼ中央）
BB = (35.55, 139.60, 35.80, 139.88)   # 南, 西, 北, 東
PX = 10.0                             # マスクの 1 画素（m）
SEA_SEED = (35.570, 139.860)          # 東京湾の中（緯度, 経度）
SOURCES = ["地図（海岸線・川・公園・道路・鉄道）：© OpenStreetMap contributors"]


def xy(lat, lon):
    return ((lon - ORIGIN[0]) * 111320.0 * math.cos(math.radians(ORIGIN[1])), (lat - ORIGIN[1]) * 110946.0)


def simp(pts, tol, closed=False):
    if len(pts) < 3:
        return [[round(x, 1), round(y, 1)] for x, y in pts]
    a = cv2.approxPolyDP(np.array(pts, dtype=np.float32).reshape(-1, 1, 2), tol, closed).reshape(-1, 2)
    return [[round(float(x), 1), round(float(y), 1)] for x, y in a]


def area(ring):
    a = np.array(ring)
    return abs(float(np.dot(a[:, 0], np.roll(a[:, 1], -1)) - np.dot(a[:, 1], np.roll(a[:, 0], -1)))) / 2


def rings_of(e):
    if e["type"] == "way":
        g = [xy(p["lat"], p["lon"]) for p in e.get("geometry", [])]
        return [g] if len(g) >= 4 and g[0] == g[-1] else []
    segs = [[xy(p["lat"], p["lon"]) for p in m["geometry"]] for m in e.get("members", []) if m.get("role") in ("outer", "") and m.get("geometry")]
    return [c for c in chains(segs) if len(c) >= 4 and math.dist(c[0], c[-1]) < 1.0]


def load(key):
    return json.loads((RAW / f"{key}.json").read_text(encoding="utf-8"))


def rail_kind(t):
    name = (t.get("name") or "") + (t.get("operator") or "")
    if t.get("railway") == "subway":
        return "subway"
    if t.get("railway") in ("monorail", "light_rail"):
        return "light"
    if "新幹線" in name or t.get("highspeed") == "yes":
        return "shinkansen"
    if any(k in name for k in ("JR", "東日本旅客鉄道", "山手", "東海道", "中央", "東北本線", "総武", "京浜東北", "常磐", "埼京", "京葉", "横須賀", "品鶴", "貨物")):
        return "jr"
    return "private"


def level_of(t):
    try:
        layer = int(float(t.get("layer", "0")))
    except ValueError:
        layer = 0
    return -1 if (t.get("tunnel") not in (None, "no") or layer < 0) else (1 if (t.get("bridge") not in (None, "no") or layer > 0) else 0)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    x0, y0 = xy(BB[0], BB[1])
    x1, y1 = xy(BB[2], BB[3])
    W, H = int((x1 - x0) / PX), int((y1 - y0) / PX)
    to_px = lambda pts: np.array([[(x - x0) / PX, (y1 - y) / PX] for x, y in pts], dtype=np.int32)

    # 山手線（外回りの線路をつないで 1 周の線にする）
    ym = chains([[xy(p["lat"], p["lon"]) for p in e["geometry"]] for e in load("yamanote") if e["type"] == "way"])
    ym.sort(key=len, reverse=True)
    loop = ym[0]
    length = sum(math.dist(loop[i], loop[i + 1]) for i in range(len(loop) - 1))
    print(f"山手線: {len(ym)} 本につながった / 最長 {length / 1000:.2f} km / 端のずれ {math.dist(loop[0], loop[-1]):.1f} m")

    # 鉄道
    by = {}
    for e in load("rails"):
        t = e.get("tags", {})
        by.setdefault((t.get("name") or "", rail_kind(t), level_of(t)), []).append([xy(p["lat"], p["lon"]) for p in e["geometry"]])
    rails = []
    for (name, kind, level), segs in sorted(by.items()):
        for ch in chains(segs):
            if len(ch) >= 2:
                rails.append({"name": name, "kind": kind, "level": level, "pts": simp(ch, 2.0)})
    # 幹線道路
    by = {}
    for e in load("roads"):
        t = e.get("tags", {})
        by.setdefault((t.get("highway"), t.get("name") or t.get("ref") or ""), []).append([xy(p["lat"], p["lon"]) for p in e["geometry"]])
    roads = []
    for (cls, name), segs in sorted(by.items()):
        for ch in chains(segs):
            if len(ch) >= 2:
                roads.append({"cls": cls, "name": name, "pts": simp(ch, 3.0)})
    # 水面・海岸線
    mask = np.zeros((H, W), np.uint8)
    coast, water = [], []
    wl = load("water")
    for ch in chains([[xy(p["lat"], p["lon"]) for p in e["geometry"]] for e in wl if e["type"] == "way" and e.get("tags", {}).get("natural") == "coastline"]):
        coast.append(simp(ch, 3.0))
        cv2.polylines(mask, [to_px(ch)], False, 128, 2)
    seed = to_px([xy(*SEA_SEED)])[0]
    ff = np.zeros((H + 2, W + 2), np.uint8)
    cv2.floodFill(mask, ff, (int(seed[0]), int(seed[1])), 255)
    sea_ratio = float((mask == 255).mean())
    mask[mask == 128] = 0
    for e in wl:
        t = e.get("tags", {})
        if t.get("natural") == "coastline":
            continue
        for r in rings_of(e):
            cv2.fillPoly(mask, [to_px(r)], 255)
            if area(r) >= 3000:
                water.append({"name": t.get("name") or "", "kind": t.get("water") or t.get("waterway") or "water", "ring": simp(r, 2.5, True)})
    # 公園・緑地
    parks = []
    for e in load("parks"):
        t = e.get("tags", {})
        for r in rings_of(e):
            if area(r) >= 15000:
                parks.append({"name": t.get("name") or "", "kind": t.get("leisure") or t.get("landuse") or t.get("natural") or "", "area_m2": round(area(r)), "ring": simp(r, 3.0, True)})
    parks.sort(key=lambda p: -p["area_m2"])
    GEO.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(GEO / "tokyo_water.png"), mask)
    out = {"origin": list(ORIGIN), "bbox_m": [round(x0), round(y0), round(x1), round(y1)], "sources": SOURCES,
           "water_mask": {"file": "tokyo_water.png", "px_m": PX, "width": W, "height": H, "note": "左上 = (bbox_m[0], bbox_m[3])。白 = 水面"},
           "yamanote": simp(loop, 1.5), "rails": rails, "roads": roads, "coast": coast, "water": water, "parks": parks}
    (GEO / "tokyo_base.json").write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"鉄道 {len(rails)} 本 / 道路 {len(roads)} 本 / 海岸線 {len(coast)} 本 / 水面 {len(water)} / 公園 {len(parks)}（最大 {[p['name'] for p in parks[:6]]}）")
    print(f"海の割合 {sea_ratio * 100:.1f}%（50% を超えたら塗りが漏れている）/ json {(GEO / 'tokyo_base.json').stat().st_size / 1e6:.1f}MB / マスク {W}x{H}")


if __name__ == "__main__":
    main()
