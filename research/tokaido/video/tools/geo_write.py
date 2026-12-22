"""geo_raw/built/<slug>.npz（PLATEAU の建物）と geo_raw/osm/<slug>.json（線路・ビルの外形）から、
動画で使う graphics/geo/<slug>.glb と graphics/geo/<slug>.json を書き出す。

  python tools/geo_write.py            # そろっている駅をすべて
  python tools/geo_write.py 大崎
"""
import json
import math
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / ".pydeps"))
import numpy as np  # noqa: E402

RAW = ROOT / "geo_raw"
GEO = ROOT / "graphics" / "geo"
SOURCES = ["国土交通省 3D都市モデル Project PLATEAU（東京都23区・2025年度）を加工して作成", "線路・建物名：© OpenStreetMap contributors"]
# 駅ごとに、名前をつけて見せる路線（それ以外の本線は other）
SHOW = {"大崎": ["yamanote", "rinkai", "saikyo", "shonan-shinjuku"], "秋葉原": ["yamanote", "tx"], "日暮里": ["yamanote", "toneri", "keisei"],
        "品川": ["yamanote", "shinkansen"], "新大久保": ["yamanote"], "東京": ["yamanote", "ueno-tokyo", "shinkansen"],
        "大塚": ["yamanote"], "有楽町": ["yamanote", "shinkansen"], "渋谷": ["yamanote", "toyoko", "fukutoshin", "saikyo", "shonan-shinjuku"]}
ROUTE_NAME = {"yamanote": "山手線", "rinkai": "りんかい線", "saikyo": "埼京線", "shonan-shinjuku": "湘南新宿ライン", "tx": "つくばエクスプレス",
              "toneri": "日暮里・舎人ライナー", "keisei": "京成線", "toyoko": "東急東横線", "fukutoshin": "副都心線",
              "ueno-tokyo": "上野東京ライン", "shinkansen": "東海道新幹線", "other": "その他の路線"}
# OSM の建物名（部分一致）→ 表示名・開業年（年は script.md の付録で確認したものだけ）
LM = [("ThinkPark", "ThinkPark Tower", 2007), ("NBF大崎", "ソニーシティ大崎（現 NBF大崎ビル）", 2011), ("ゲートシティ大崎", "ゲートシティ大崎", None),
      ("ヨドバシ", "ヨドバシAkiba", 2005), ("秋葉原UDX", "秋葉原UDX", 2006), ("秋葉原ダイビル", "秋葉原ダイビル", None),
      ("ステーションガーデンタワー", "ステーションガーデンタワー", None), ("ステーションポートタワー", "ステーションポートタワー", None),
      ("ステーションプラザタワー", "ステーションプラザタワー", None),
      ("品川イーストワンタワー", "品川グランドコモンズ", 2003), ("太陽生命品川ビル", "品川グランドコモンズ", 2003), ("キヤノン", "品川グランドコモンズ", 2003),
      ("品川グランドセントラルタワー", "品川グランドコモンズ", 2003), ("三菱重工", "品川グランドコモンズ", 2003), ("品川インターシティ", "品川インターシティ", None),
      ("丸の内駅舎", "東京駅 丸の内駅舎", 2012), ("新丸の内ビルディング", "新丸の内ビルディング", None), ("丸の内ビルディング", "丸の内ビルディング", None),
      ("JPタワー", "JPタワー（KITTE）", None), ("KITTE", "JPタワー（KITTE）", None), ("グラントウキョウ", "グラントウキョウ", None),
      ("アトレヴィ", "アトレヴィ大塚", 2013), ("大塚南口ビル", "アトレヴィ大塚", 2013), ("OMO5", "星野リゾート OMO5 東京大塚", 2018), ("星野リゾート", "星野リゾート OMO5 東京大塚", 2018),
      ("東京交通会館", "東京交通会館", None), ("有楽町マリオン", "有楽町マリオン", None), ("有楽町イトシア", "有楽町イトシア", None), ("東京国際フォーラム", "東京国際フォーラム", None),
      ("渋谷ヒカリエ", "渋谷ヒカリエ", None), ("渋谷スクランブルスクエア", "渋谷スクランブルスクエア", None), ("渋谷ストリーム", "渋谷ストリーム", None), ("渋谷マークシティ", "渋谷マークシティ", None)]


def local_xy(lat, lon, st):
    return ((lon - st["lon"]) * 111320.0 * math.cos(math.radians(st["lat"])), (lat - st["lat"]) * 110946.0)


def in_poly(px, py, poly):
    """px, py: 配列。poly: [(x, y), ...] → 内側なら True の配列"""
    inside = np.zeros(len(px), bool)
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        if y1 == y2:
            continue
        cond = ((y1 > py) != (y2 > py)) & (px < (x2 - x1) * (py - y1) / (y2 - y1) + x1)
        inside ^= cond
    return inside


def chains(segs):
    """端点が同じ折れ線をつないで長い線にする。segs: [[(x, y), ...], ...]"""
    key = lambda p: (round(p[0], 1), round(p[1], 1))
    segs = [list(s) for s in segs if len(s) >= 2]
    out = []
    while segs:
        cur = segs.pop()
        grown = True
        while grown:
            grown = False
            for i, s in enumerate(segs):
                if key(s[0]) == key(cur[-1]):
                    cur += s[1:]
                elif key(s[-1]) == key(cur[-1]):
                    cur += s[-2::-1]
                elif key(s[-1]) == key(cur[0]):
                    cur = s[:-1] + cur
                elif key(s[0]) == key(cur[0]):
                    cur = s[:0:-1] + cur
                else:
                    continue
                segs.pop(i)
                grown = True
                break
        out.append(cur)
    return out


def write_glb(path, meshes):
    """meshes: [(name, P float32 (n,3), N float32 (n,3), B float32 (n,2), F uint32 (m,3))]"""
    buf = bytearray()
    views, accs, gl_meshes, nodes = [], [], [], []

    def add(arr, target, ctype, typ, minmax=False):
        while len(buf) % 4:
            buf.append(0)
        views.append({"buffer": 0, "byteOffset": len(buf), "byteLength": arr.nbytes, "target": target})
        buf.extend(arr.tobytes())
        acc = {"bufferView": len(views) - 1, "componentType": ctype, "count": int(arr.shape[0] if typ != "SCALAR" else arr.size), "type": typ}
        if minmax:
            acc["min"] = [float(v) for v in arr.min(0)]
            acc["max"] = [float(v) for v in arr.max(0)]
        accs.append(acc)
        return len(accs) - 1

    for name, P, N, B, F in meshes:
        a = {"POSITION": add(P, 34962, 5126, "VEC3", True), "NORMAL": add(N, 34962, 5126, "VEC3"), "_BLDG": add(B, 34962, 5126, "VEC2")}
        idx = add(F.reshape(-1), 34963, 5125, "SCALAR")
        gl_meshes.append({"name": name, "primitives": [{"attributes": a, "indices": idx, "mode": 4}]})
        nodes.append({"name": name, "mesh": len(gl_meshes) - 1})
    while len(buf) % 4:
        buf.append(0)
    g = {"asset": {"version": "2.0", "generator": "yamanote geo_write.py"}, "scene": 0, "scenes": [{"nodes": list(range(len(nodes)))}],
         "nodes": nodes, "meshes": gl_meshes, "accessors": accs, "bufferViews": views, "buffers": [{"byteLength": len(buf)}]}
    js = json.dumps(g, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    js += b" " * (-len(js) % 4)
    path.write_bytes(struct.pack("<4sII", b"glTF", 2, 12 + 8 + len(js) + 8 + len(buf)) + struct.pack("<I4s", len(js), b"JSON") + js
                     + struct.pack("<I4s", len(buf), b"BIN\x00") + bytes(buf))


def build(st, radius):
    name, slug = st["name"], st["slug"]
    z = np.load(RAW / "built" / f"{slug}.npz")
    P, N, F, VB, cen, hgt, lod = z["P"], z["N"], z["F"], z["VB"], z["center"], z["height"], z["lod"]
    ln = np.linalg.norm(N, axis=1, keepdims=True)
    N = np.where(ln > 1e-6, N / np.maximum(ln, 1e-6), np.array([[0, 1, 0]], np.float32)).astype(np.float32)
    rnd = ((np.arange(len(hgt)) * 2654435761) % 4294967296 / 4294967296.0).astype(np.float32)
    B = np.stack([hgt[VB].astype(np.float32), rnd[VB]], 1)
    osm = json.loads((RAW / "osm" / f"{slug}.json").read_text(encoding="utf-8"))
    # ビル（OSM の外形の中に中心がある PLATEAU の建物を、名前つきの別メッシュにする）
    groups = {}
    for e in osm["landmarks"]:
        nm = e["tags"].get("name", "")
        hit = next(((disp, yr) for key, disp, yr in LM if key in nm), None)
        if e["type"] == "way" and e.get("geometry"):
            rings = [[local_xy(p["lat"], p["lon"], st) for p in e["geometry"]]]
        else:  # リレーション：外周がいくつかの線に分かれているので、つないで輪にする
            rings = chains([[local_xy(p["lat"], p["lon"], st) for p in m["geometry"]]
                            for m in e.get("members", []) if m.get("role") in ("outer", "outline") and m.get("geometry")])
        if not hit or not rings:
            continue
        sel = np.zeros(len(hgt), bool)
        for poly in rings:
            if len(poly) >= 3:
                sel |= in_poly(cen[:, 0], cen[:, 1], poly)
        if sel.any():
            g = groups.setdefault(hit[0], {"year": hit[1], "sel": np.zeros(len(hgt), bool), "osm": []})
            g["sel"] |= sel
            g["osm"].append(nm)
    taken = np.zeros(len(hgt), bool)
    meshes, landmarks = [], []

    def sub(mask_b, label):
        vm = mask_b[VB]
        fm = vm[F].all(1)
        remap = np.cumsum(vm) - 1
        return (label, P[vm], N[vm], B[vm], remap[F[fm]].astype(np.uint32))

    for disp, g in groups.items():
        sel = g["sel"] & ~taken
        if not sel.any():
            continue
        taken |= sel
        meshes.append(sub(sel, f"lm:{disp}"))
        w = hgt[sel]
        c = (cen[sel] * w[:, None]).sum(0) / w.sum()
        lm = {"name": disp, "x": round(float(c[0]), 1), "y": round(float(c[1]), 1), "h": round(float(hgt[sel].max()), 1), "mesh": f"lm:{disp}"}
        if g["year"]:
            lm["year"] = g["year"]
        landmarks.append(lm)
    meshes.insert(0, sub(~taken, "buildings"))
    GEO.mkdir(parents=True, exist_ok=True)
    write_glb(GEO / f"{slug}.glb", meshes)
    # 線路
    route_of = {}
    for e in osm["rails"]:
        if e["type"] == "rt":
            route_of.setdefault(e["id"], []).append(e["tags"]["route"])
    by = {}
    for e in osm["rails"]:
        if e["type"] != "way" or e["tags"].get("service") in ("yard", "siding", "crossover", "spur"):
            continue
        t = e["tags"]
        try:
            layer = int(float(t.get("layer", "0")))
        except ValueError:
            layer = 0
        level = -1 if (t.get("tunnel") not in (None, "no") or layer < 0) else (1 if (t.get("bridge") not in (None, "no") or layer > 0) else 0)
        pts = [local_xy(p["lat"], p["lon"], st) for p in e["geometry"]]
        routes = [r for r in route_of.get(e["id"], []) if r in SHOW[name]] or ["other"]
        for r in routes:
            by.setdefault((r, level), []).append(pts)
    rails = []
    for (r, level), segs in sorted(by.items()):
        for ch in chains(segs):
            ch = [p for p in ch if math.hypot(*p) <= radius + 250]
            if len(ch) >= 2:
                rails.append({"name": ROUTE_NAME[r], "route": r, "level": level, "pts": [[round(x, 1), round(y, 1)] for x, y in ch]})
    meta = {"station": name, "center": [st["lon"], st["lat"]], "radius_m": radius, "sources": SOURCES,
            "stats": {"buildings": int(len(hgt)), "lod2": int((lod == 2).sum()), "lod1": int((lod == 1).sum()), "max_height_m": round(float(hgt.max()), 1)},
            "rails": rails, "landmarks": landmarks}
    (GEO / f"{slug}.json").write_text(json.dumps(meta, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    rc = {}
    for r in rails:
        rc[r["route"]] = rc.get(r["route"], 0) + 1
    print(f"{name}: glb {(GEO / (slug + '.glb')).stat().st_size / 1e6:.1f}MB / 線路 {rc} / ビル {[(l['name'], l['h'], l.get('year')) for l in landmarks]}")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    src = (ROOT / "graphics" / "stations.js").read_text(encoding="utf-8")
    sts = {s["name"]: s for s in json.loads(src[src.index("["):src.rindex("]") + 1])}
    radius = json.loads((RAW / "manifest.json").read_text(encoding="utf-8"))["radius_m"]
    for name in (sys.argv[1:] or list(SHOW)):
        st = sts[name]
        if (RAW / "built" / f"{st['slug']}.npz").exists() and (RAW / "osm" / f"{st['slug']}.json").exists():
            build(st, radius)
        else:
            print(name, ": まだデータがそろっていません")


if __name__ == "__main__":
    main()
