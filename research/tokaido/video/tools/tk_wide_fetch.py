"""第 3 版の追加データ（取得済みは飛ばす。何度実行してもよい）。
  python tools/tk_wide_fetch.py [dem] [osm] [probe] [bldg]
- dem  : 国土地理院 標高タイル z11 を広い範囲（北緯 34.55〜36.10・東経 138.40〜140.90）に増やす → geo_raw/dem/11/
- osm  : OpenStreetMap（Overpass）の広域データ → geo_raw/wide/*.json、そろったら geo_raw/wide/READY
- probe: 国土地理院ベクトルタイル 1 枚を取り、層の名前と建物の数を表示する（形式の確認）
- bldg : 国土地理院ベクトルタイルの建物の外形（11 駅の周り）→ geo_raw/gsi_tiles/、geo_raw/gsi_bldg/<slug>.json、READY
出典: 国土地理院（地理院タイル）／© OpenStreetMap contributors（ODbL）
"""
import concurrent.futures as cf, json, math, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from tk_geo_fetch import RAW, fetch_bin, overpass, save, stations, tile_xy   # noqa: E402

S, W, N, E = 34.55, 138.40, 36.10, 140.90
WB = f"({S},{W},{N},{E})"
BLDG = ["茅ケ崎", "大磯", "二宮", "国府津", "鴨宮", "早川", "根府川", "真鶴", "湯河原", "平塚", "小田原"]
R_BLDG = {"平塚": 1350}
ZB = 16
VT = "https://cyberjapandata.gsi.go.jp/xyz/experimental_bvmap/{z}/{x}/{y}.pbf"


def do_dem():
    x0, y0 = tile_xy(N, W, 11)
    x1, y1 = tile_xy(S, E, 11)
    jobs = [(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)]
    with cf.ThreadPoolExecutor(4) as ex:
        sizes = list(ex.map(lambda j: fetch_bin(f"https://cyberjapandata.gsi.go.jp/xyz/dem_png/11/{j[0]}/{j[1]}.png", RAW / "dem" / "11" / str(j[0]) / f"{j[1]}.png"), jobs))
    print(f"標高タイル z11: {len(jobs)} 枚のうち {sum(1 for s in sizes if s > 0)} 枚 / {sum(s for s in sizes if s > 0) / 1e6:.1f} MB / 海だけ {sum(1 for s in sizes if s == 0)} / 失敗 {sum(1 for s in sizes if s < 0)}", flush=True)
    return all(s >= 0 for s in sizes)


def do_osm():
    peaks = "富士山|箱根山|神山|金時山|大山|丹沢山|蛭ヶ岳|塔ノ岳|天城山|万三郎岳|愛鷹山|越前岳|鋸山|三原山|筑波山|雲取山|大室山|達磨山|高尾山"
    q = {
        "coast": f'[out:json][timeout:600];way["natural"="coastline"]{WB};out tags geom;',
        "water": f'[out:json][timeout:900];(way["waterway"="river"]["name"]{WB};wr["natural"="water"]["name"]["water"~"^(lake|reservoir|river|lagoon)$"]{WB};wr["natural"="water"]["name"~"(湖|沼|浦)$"]{WB};);out tags geom;',
        "roads": f'[out:json][timeout:900];way["highway"~"^(motorway|trunk)$"]{WB};out tags geom;',
        "rails": f'[out:json][timeout:900];way["railway"="rail"]["service"!~"."]{WB};out tags geom;',
        "admin": f'[out:json][timeout:600];rel["boundary"="administrative"]["admin_level"="4"]{WB};out tags;way(r){WB};out tags geom;',
        "places": (f'[out:json][timeout:300];(node["place"="city"]{WB};node["natural"="peak"]["name"~"^({peaks})$"]{WB};'
                   f'node["natural"~"^(bay|cape|peninsula|strait)$"]["name"]{WB};nwr["place"~"^(island|sea)$"]["name"]{WB};);out tags center;'),
    }
    for key, query in q.items():
        save(RAW / "wide" / f"{key}.json", lambda query=query: overpass(query, tries=30)["elements"])
    ok = all((RAW / "wide" / f"{k}.json").exists() for k in q)
    for k in q:
        f = RAW / "wide" / f"{k}.json"
        print(f"  {k}: {f.stat().st_size / 1e6:.1f} MB" if f.exists() else f"  {k}: 無し", flush=True)
    return ok


# ---- ベクトルタイル（Mapbox Vector Tile）の最小限の読み取り ----
def _varint(b, i):
    v = s = 0
    while True:
        c = b[i]; i += 1
        v |= (c & 0x7F) << s
        if c < 0x80:
            return v, i
        s += 7


def _fields(b):
    i = 0
    while i < len(b):
        key, i = _varint(b, i)
        f, wt = key >> 3, key & 7
        if wt == 0:
            v, i = _varint(b, i)
        elif wt == 2:
            n, i = _varint(b, i); v = b[i:i + n]; i += n
        elif wt == 5:
            v = b[i:i + 4]; i += 4
        elif wt == 1:
            v = b[i:i + 8]; i += 8
        else:
            raise ValueError("wire type")
        yield f, wt, v


def _packed(b):
    i, out = 0, []
    while i < len(b):
        v, i = _varint(b, i); out.append(v)
    return out


def _value(b):
    import struct
    for f, wt, v in _fields(b):
        if f == 1: return v.decode("utf-8", "replace")
        if f == 2: return struct.unpack("<f", v)[0]
        if f == 3: return struct.unpack("<d", v)[0]
        if f in (4, 5): return v
        if f == 6: return (v >> 1) ^ -(v & 1)
        if f == 7: return bool(v)
    return None


def read_tile(data):
    """{層の名前: {"extent": n, "features": [{"type": t, "tags": {...}, "rings": [[(x, y), ...], ...]}]}}"""
    import gzip
    if data[:2] == b"\x1f\x8b":
        data = gzip.decompress(data)
    layers = {}
    for f, wt, v in _fields(data):
        if f != 3: continue
        name, feats, keys, vals, extent = "", [], [], [], 4096
        for g, w2, x in _fields(v):
            if g == 1: name = x.decode("utf-8")
            elif g == 2: feats.append(x)
            elif g == 3: keys.append(x.decode("utf-8"))
            elif g == 4: vals.append(_value(x))
            elif g == 5: extent = x
        out = []
        for fb in feats:
            tags, typ, geom = [], 0, []
            for g, w2, x in _fields(fb):
                if g == 2: tags = _packed(x)
                elif g == 3: typ = x
                elif g == 4: geom = _packed(x)
            rings, cur, cx, cy, i = [], [], 0, 0, 0
            while i < len(geom):
                cmd, cnt = geom[i] & 7, geom[i] >> 3; i += 1
                if cmd in (1, 2):
                    for _ in range(cnt):
                        dx, dy = geom[i], geom[i + 1]; i += 2
                        cx += (dx >> 1) ^ -(dx & 1); cy += (dy >> 1) ^ -(dy & 1)
                        if cmd == 1 and cur:
                            rings.append(cur); cur = []
                        cur.append((cx, cy))
                elif cmd == 7 and cur:
                    rings.append(cur); cur = []
            if cur: rings.append(cur)
            out.append({"type": typ, "tags": {keys[tags[k]]: vals[tags[k + 1]] for k in range(0, len(tags) - 1, 2)}, "rings": rings})
        layers[name] = {"extent": extent, "features": out}
    return layers


def _area(r):
    return sum(r[i][0] * r[(i + 1) % len(r)][1] - r[(i + 1) % len(r)][0] * r[i][1] for i in range(len(r))) * .5


def _clip(ring, lo, hi):
    """タイルの正方形 [lo, hi] で切る（隣のタイルと重ならないように）。"""
    def cut(pts, inside, cross):
        out = []
        for i, p in enumerate(pts):
            q = pts[i - 1]
            if inside(p):
                if not inside(q): out.append(cross(q, p))
                out.append(p)
            elif inside(q):
                out.append(cross(q, p))
        return out
    def xs(v):
        return lambda a, b: (v, a[1] + (b[1] - a[1]) * (v - a[0]) / (b[0] - a[0]))
    def ys(v):
        return lambda a, b: (a[0] + (b[0] - a[0]) * (v - a[1]) / (b[1] - a[1]), v)
    for inside, cross in ((lambda p: p[0] >= lo, xs(lo)), (lambda p: p[0] <= hi, xs(hi)), (lambda p: p[1] >= lo, ys(lo)), (lambda p: p[1] <= hi, ys(hi))):
        ring = cut(ring, inside, cross)
        if len(ring) < 3: return []
    return ring


def _lonlat(z, x, y, px, py, extent):
    n = 2 ** z
    fx, fy = (x + px / extent) / n, (y + py / extent) / n
    return round(fx * 360 - 180, 7), round(math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * fy)))), 7)


def do_probe():
    st = stations()["真鶴"]
    for z in (16, 15, 17, 14):
        x, y = tile_xy(st["lat"], st["lon"], z)
        dest = RAW / "gsi_tiles" / str(z) / str(x) / f"{y}.pbf"
        n = fetch_bin(VT.format(z=z, x=x, y=y), dest, tries=4)
        if n <= 0:
            print(f"z{z}: 取得できず（{n}）", flush=True); continue
        lay = read_tile(dest.read_bytes())
        print(f"z{z}: {n / 1e3:.0f} KB  層 = " + ", ".join(f"{k}({len(v['features'])})" for k, v in lay.items()), flush=True)
        b = lay.get("building")
        if b:
            import collections
            print("   building の種類:", dict(collections.Counter(str(f["tags"].get("ftCode")) for f in b["features"])), " 例:", b["features"][0]["tags"], "型", b["features"][0]["type"], flush=True)


def do_bldg():
    st = stations()
    jobs, per = set(), {}
    for name in BLDG:
        s = st[name]
        r = R_BLDG.get(name, 1050)
        dla, dlo = r / 110946, r / (111320 * math.cos(math.radians(s["lat"])))
        x0, y0 = tile_xy(s["lat"] + dla, s["lon"] - dlo, ZB)
        x1, y1 = tile_xy(s["lat"] - dla, s["lon"] + dlo, ZB)
        per[name] = [(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)]
        jobs |= set(per[name])
    with cf.ThreadPoolExecutor(4) as ex:
        sizes = list(ex.map(lambda j: fetch_bin(VT.format(z=ZB, x=j[0], y=j[1]), RAW / "gsi_tiles" / str(ZB) / str(j[0]) / f"{j[1]}.pbf"), sorted(jobs)))
    print(f"ベクトルタイル z{ZB}: {len(jobs)} 枚 / {sum(s for s in sizes if s > 0) / 1e6:.1f} MB / 無し {sum(1 for s in sizes if s == 0)} / 失敗 {sum(1 for s in sizes if s < 0)}", flush=True)
    out_dir = RAW / "gsi_bldg"
    out_dir.mkdir(exist_ok=True)
    for name in BLDG:
        s = st[name]
        r = R_BLDG.get(name, 1050)
        blds = []
        for x, y in per[name]:
            f = RAW / "gsi_tiles" / str(ZB) / str(x) / f"{y}.pbf"
            if not f.exists() or f.stat().st_size == 0: continue
            lay = read_tile(f.read_bytes()).get("building")
            if not lay: continue
            ext = lay["extent"]
            for ft in lay["features"]:
                if ft["type"] != 3 or not ft["rings"]: continue
                sign = None
                for ring in ft["rings"]:
                    if len(ring) < 3: continue
                    a = _area(ring)
                    if a == 0: continue
                    if sign is None: sign = a > 0
                    if (a > 0) != sign: continue        # 穴は外形だけ使うので捨てる
                    cut = any(p[0] < 0 or p[0] > ext or p[1] < 0 or p[1] > ext for p in ring)
                    rr = _clip(ring, 0, ext) if cut else ring
                    if len(rr) < 3: continue
                    ll = [_lonlat(ZB, x, y, px, py, ext) for px, py in rr]
                    cx, cy = sum(p[0] for p in ll) / len(ll), sum(p[1] for p in ll) / len(ll)
                    if math.hypot((cx - s["lon"]) * 111320 * math.cos(math.radians(s["lat"])), (cy - s["lat"]) * 110946) > r: continue
                    blds.append({"ring": [list(p) for p in ll], "kind": str(ft["tags"].get("ftCode", "")), "cut": cut})
        (out_dir / f"{s['slug']}.json").write_text(json.dumps({"source": "国土地理院ベクトルタイル", "zoom": ZB, "buildings": blds}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        print(f"  {name}: {len(blds)} 棟（うちタイル境で切れた外形 {sum(1 for b in blds if b['cut'])}）", flush=True)
    return all(s >= 0 for s in sizes)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    for w in sys.argv[1:] or ["dem", "osm"]:
        ok = {"dem": do_dem, "osm": do_osm, "probe": do_probe, "bldg": do_bldg}[w]()
        if w == "osm" and ok and (RAW / "wide").exists():
            (RAW / "wide" / "READY").write_text("ok", encoding="utf-8")
        if w == "bldg" and ok:
            (RAW / "gsi_bldg" / "READY").write_text("ok", encoding="utf-8")
