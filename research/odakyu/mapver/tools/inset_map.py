"""ワイプの路線図の下地：陸の輪郭と主な川を、東・南 km の座標で graphics/geo/inset.json に書く。
陸：標高データ coast.dem（海＝欠測）から。川：OpenStreetMap の名前つきの川のうち、小田急線の近くを流れるもの。"""
import json, math, sys
from pathlib import Path
import cv2, numpy as np
sys.stdout.reconfigure(encoding="utf-8")
R = Path(__file__).resolve().parent.parent
G, O = R / "graphics/geo", (139.42, 35.39)
xy = lambda la, lo: ((lo - O[0]) * 111.32 * math.cos(math.radians(O[1])), (O[1] - la) * 110.946)
d = np.frombuffer((G / "coast.dem").read_bytes(), np.uint16).reshape(4097, 4097)
print("標高 0 の割合", (d == 0).mean(), "値の例", np.unique(d)[:6])
# 陸の輪郭は OSM の海岸線（左が陸）から塗り分ける：線で区切った連結領域ごとに、標高の有無で陸海を決める
S = 4096 / 96 * 2                                   # 1 km あたりの画素（約 12 m）
px = lambda p: ((p[0] + 48) * S, (p[1] + 48) * S)
N = 8193
wall = np.zeros((N, N), np.uint8)
coast = json.load(open(R.parent / "video/geo_raw/wide/coast.json", encoding="utf-8"))
for w in coast:
    if "geometry" not in w: continue
    q = np.array([px(xy(p["lat"], p["lon"])) for p in w["geometry"]])
    cv2.polylines(wall, [np.round(q).astype(np.int32)], False, 255, 1)
n, lab = cv2.connectedComponents((wall == 0).astype(np.uint8), connectivity=4)
big = cv2.resize((d > 0).astype(np.float32), (N, N), interpolation=cv2.INTER_NEAREST)
area = np.bincount(lab.ravel(), minlength=n); land = np.bincount(lab.ravel(), weights=big.ravel(), minlength=n)
isl = land / np.maximum(area, 1) > .5; isl[0] = True
mask = isl[lab].astype(np.uint8) * 255
print("領域", n, "陸の割合", (mask > 0).mean())
con, _ = cv2.findContours(mask, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
polys = []
for c in con:
    if cv2.contourArea(c) < 60: continue
    c = cv2.approxPolyDP(c, .9, True)[:, 0]
    polys.append([[round(x / S - 48, 3), round(y / S - 48, 3)] for x, y in c])
lines = json.load(open(G / "odakyu-route.json", encoding="utf-8"))
route = np.concatenate([np.array(v) for v in lines.values()])
MAIN = "多摩川 鶴見川 境川 引地川 相模川 中津川 小鮎川 目久尻川 酒匂川 金目川 早川 神田川 野川 大栗川 恩田川 渋田川 花水川".split()
rivers = {}
for w in json.load(open(R.parent / "video/geo_raw/wide/water.json", encoding="utf-8")):
    t = w.get("tags", {})
    if t.get("name") not in MAIN or t.get("waterway") != "river" or "geometry" not in w or not t.get("name"): continue
    q = np.array([xy(p["lat"], p["lon"]) for p in w["geometry"]])
    if min(np.hypot(*(route - p).T).min() for p in q[:: max(1, len(q) // 40)]) > 5: continue
    rivers.setdefault(t["name"], []).append([[round(a, 3), round(b, 3)] for a, b in q])
print({k: len(v) for k, v in rivers.items()})
(G / "inset.json").write_text(json.dumps(dict(land=polys, rivers=rivers), ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
print("輪郭", len(polys), "点", sum(map(len, polys)), (G / "inset.json").stat().st_size)
print("線路", len(route), route[0], route[-1])
im = np.full((1500, 1500, 3), (200, 150, 70), np.uint8); f = lambda p: np.round((np.array(p) + 48) * 1500 / 96).astype(np.int32)
cv2.fillPoly(im, [f(p) for p in polys], (190, 225, 205)); 
for v in rivers.values():
    for l in v: cv2.polylines(im, [f(l)], False, (230, 170, 80), 2)
(R / "out/review_me").mkdir(parents=True, exist_ok=True)
for v in lines.values(): cv2.polylines(im, [f(v)], False, (230, 90, 20), 5)
cv2.imwrite(str(R / "out/review_me/inset_base.png"), im)
