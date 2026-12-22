"""東海道線の動画に使う地理データをまとめて取得する（取得済みは飛ばす。何度実行してもよい）。
  python tools/tk_geo_fetch.py [osm] [dem] [plateau]     # 引数なしは全部
- osm    : OpenStreetMap（Overpass API）。路線図の下地（海岸線・水面・主な道路と鉄道・緑地）、東海道線の線路、各駅周辺（線路・道路・公園・ホーム・名前つきの建物・建物の外形）
           → geo_raw/osm_base/*.json, geo_raw/osm/<slug>.json, geo_raw/osm_area/<slug>.json, geo_raw/osm_named/<slug>.json, geo_raw/osm_bldg/<slug>.json
- dem    : 国土地理院 標高タイル（DEM10B の PNG）。全体は z11、駅周辺は z14 → geo_raw/dem/<z>/<x>/<y>.png
- plateau: 国土交通省 Project PLATEAU の建築物 3D Tiles（geo_raw/plan.json にあるタイル）→ geo_raw/<市区町村コード>/
出典: © OpenStreetMap contributors（ODbL）／国土地理院（地理院タイル）／国土交通省 Project PLATEAU
"""
import concurrent.futures as cf, json, math, sys, time, urllib.parse, urllib.request
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "geo_raw"
UA = {"User-Agent": "Mozilla/5.0 (data fetch script)"}
API = ["https://overpass-api.de/api/interpreter", "https://overpass.kumi.systems/api/interpreter", "https://overpass.private.coffee/api/interpreter",
       "https://maps.mail.ru/osm/tools/overpass/api/interpreter"]
BB = "(35.03,138.98,35.74,139.88)"          # 南,西,北,東（熱海〜東京。伊豆の付け根から東京湾まで）
CITY = ["新橋", "川崎", "横浜", "戸塚", "大船", "藤沢", "辻堂", "平塚", "小田原", "熱海"]   # 駅前の 3D を作る駅（東京・品川は 1 作目のものを使う）
MAPONLY = ["茅ケ崎", "大磯", "二宮", "国府津", "鴨宮", "早川", "根府川", "真鶴", "湯河原"]
R_CITY = {"平塚": 1250}
ROUTES = {"tokaido": "東海道線|東海道本線|上野東京ライン", "yokosuka": "横須賀線|総武快速", "keihin-tohoku": "京浜東北線|根岸線", "shonan-shinjuku": "湘南新宿ライン",
          "nambu": "南武線", "yamanote": "山手線", "shinkansen": "東海道新幹線", "keikyu": "京急|京浜急行", "tokyu": "東急|東横線", "sotetsu": "相鉄|相模鉄道",
          "minatomirai": "みなとみらい線", "blue": "ブルーライン|横浜市営地下鉄", "odakyu": "小田急", "enoden": "江ノ島電鉄|江ノ電", "monorail": "湘南モノレール",
          "sagami": "相模線", "gotemba": "御殿場線", "ito": "伊東線", "hakone-tozan": "箱根登山", "daiyuzan": "大雄山線", "yurikamome": "ゆりかもめ",
          "ginza": "銀座線", "asakusa": "浅草線"}


def stations():
    src = (ROOT / "graphics" / "stations.js").read_text(encoding="utf-8")
    return {s["name"]: s for s in json.loads(src[src.index("["):src.rindex("]") + 1])}


def overpass(q, tries=60):
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(API[i % len(API)], data=urllib.parse.urlencode({"data": q}).encode(), headers={"User-Agent": "station-map-video-script/1.0"})
            with urllib.request.urlopen(req, timeout=300) as r:
                return json.loads(r.read().decode("utf-8"))
        except Exception as e:  # noqa
            last = e
            time.sleep(min(45, 5 + 3 * i))
    raise RuntimeError(f"Overpass に接続できません: {last}")


def save(dest, make):
    if dest.exists() and dest.stat().st_size > 2:
        return
    dest.parent.mkdir(parents=True, exist_ok=True)
    try:
        data = make()
    except Exception as e:  # noqa
        print("  失敗", dest.relative_to(RAW), e, flush=True)
        return
    tmp = dest.with_suffix(dest.suffix + ".part")
    tmp.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    tmp.replace(dest)
    print("  取得", dest.relative_to(RAW), f"{dest.stat().st_size / 1e6:.2f}MB", flush=True)
    time.sleep(4)


def do_osm():
    st = stations()
    base = {
        "route": f'[out:json][timeout:240];rel["type"="route"]["route"="train"]["name"~"東海道線|東海道本線|上野東京ライン"]{BB};out tags;way(r)["railway"="rail"]{BB};out tags geom;',
        "coast": f'[out:json][timeout:240];way["natural"="coastline"]{BB};out tags geom;',
        "water": f'[out:json][timeout:300];(wr["natural"="water"]["water"!~"^(pond|pool|basin|reservoir)$"]{BB};way["waterway"~"^(river|canal)$"]{BB};wr["waterway"="riverbank"]{BB};);out tags geom;',
        "rails": f'[out:json][timeout:300];way["railway"~"^(rail|subway|light_rail|monorail)$"]["service"!~"."]{BB};out tags geom;',
        "roads": f'[out:json][timeout:300];way["highway"~"^(motorway|trunk|primary)$"]{BB};out tags geom;',
        "parks": f'[out:json][timeout:300];(wr["leisure"~"^(park|golf_course)$"]{BB};wr["landuse"="forest"]{BB};wr["natural"="wood"]{BB};wr["boundary"="national_park"]{BB};);out tags geom;',
        "admin": f'[out:json][timeout:240];rel["boundary"="administrative"]["admin_level"="4"]{BB};out tags;way(r){BB};out tags geom;',
        "places": f'[out:json][timeout:120];(node["place"~"^(city|town)$"]{BB};node["natural"="peak"]["name"~"^(箱根山|神山|金時山|大山|明神ヶ岳|幕山|岩戸山|十国峠|玄岳)$"]{BB};node["natural"~"^(cape|bay)$"]["name"]{BB};);out tags;',
    }
    for key, q in base.items():
        save(RAW / "osm_base" / f"{key}.json", lambda q=q: overpass(q)["elements"])
    import os
    order = CITY + MAPONLY
    if os.environ.get('TK_ORDER') == 'city_rev':
        order = CITY[::-1] + MAPONLY[::-1]
    for name in order:
        s = st[name]
        r = R_CITY.get(name, 950)
        a = f"(around:{r},{s['lat']},{s['lon']})"

        def rails(a=a):
            q = f'[out:json][timeout:180];\nway["railway"~"^(rail|subway|light_rail|monorail)$"]{a}->.w;\n.w out tags geom;\n'
            for key, rx in ROUTES.items():
                q += f'rel(bw.w)["type"="route"]["name"~"{rx}"]->.r; way(r.r)->.x; way.x.w; convert rt ::id=id(), route="{key}"; out;\n'
            return {"rails": overpass(q)["elements"], "landmarks": []}
        save(RAW / "osm" / f"{s['slug']}.json", rails)
        qa = (f'[out:json][timeout:180];(way["highway"]{a};wr["leisure"~"^(park|garden|pitch)$"]{a};wr["natural"~"^(water|wood|beach|coastline|scrub)$"]{a};'
              f'wr["waterway"]{a};wr["railway"="platform"]{a};wr["public_transport"="platform"]{a};wr["landuse"~"^(railway|grass|religious|cemetery|forest|farmland|orchard)$"]{a};'
              f'node["natural"="tree"]{a};);out tags geom;')
        save(RAW / "osm_area" / f"{s['slug']}.json", lambda qa=qa: overpass(qa)["elements"])
        qn = ("[out:json][timeout:120];\n(\n"
              f'  nwr["building"]["name"]{a};\n  nwr["tourism"~"^(museum|attraction|hotel|gallery)$"]["name"]{a};\n'
              f'  nwr["amenity"~"^(place_of_worship|theatre|library|townhall|university|cinema|hospital)$"]["name"]{a};\n'
              f'  nwr["shop"~"^(mall|department_store|electronics|supermarket)$"]["name"]{a};\n  nwr["leisure"~"^(park|garden|stadium)$"]["name"]{a};\n'
              f'  nwr["historic"]["name"]{a};\n);\nout tags center;\n')
        save(RAW / "osm_named" / f"{s['slug']}.json", lambda qn=qn: overpass(qn))
        # 建物の外形（PLATEAU が無い・粗い所の代わり、名札の建物の形）
        qb = f'[out:json][timeout:240];(way["building"]{a};rel["building"]{a};way["building:part"]{a};);out tags geom;'
        save(RAW / "osm_bldg" / f"{s['slug']}.json", lambda qb=qb: overpass(qb)["elements"])


def tile_xy(lat, lon, z):
    n = 2 ** z
    x = int((lon + 180.0) / 360.0 * n)
    y = int((1.0 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2.0 * n)
    return x, y


def fetch_bin(url, dest, tries=12):
    if dest.exists() and dest.stat().st_size > 0:
        return dest.stat().st_size
    last = None
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as r:
                data = r.read()
            dest.parent.mkdir(parents=True, exist_ok=True)
            tmp = dest.with_suffix(dest.suffix + ".part")
            tmp.write_bytes(data)
            tmp.replace(dest)
            return len(data)
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return 0          # 海だけのタイルなど
            last = e
        except Exception as e:  # noqa
            last = e
        time.sleep(min(30, 2 + 3 * i))
    print("  失敗", url, last, flush=True)
    return -1


def do_dem():
    st = stations()
    jobs = set()
    s, w, n, e = 35.03, 138.98, 35.74, 139.88
    x0, y0 = tile_xy(n, w, 11)
    x1, y1 = tile_xy(s, e, 11)
    jobs |= {(11, x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)}
    for name in CITY + MAPONLY + ["東京", "品川"]:
        la, lo = st[name]["lat"], st[name]["lon"]
        d = 0.02      # 約 2km 四方
        x0, y0 = tile_xy(la + d, lo - d * 1.25, 14)
        x1, y1 = tile_xy(la - d, lo + d * 1.25, 14)
        jobs |= {(14, x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)}
    with cf.ThreadPoolExecutor(4) as ex:
        sizes = list(ex.map(lambda j: fetch_bin(f"https://cyberjapandata.gsi.go.jp/xyz/dem_png/{j[0]}/{j[1]}/{j[2]}.png", RAW / "dem" / str(j[0]) / str(j[1]) / f"{j[2]}.png"), sorted(jobs)))
    print(f"標高タイル: {len(jobs)} 枚 / {sum(x for x in sizes if x > 0) / 1e6:.1f} MB / 失敗 {sum(1 for x in sizes if x < 0)}", flush=True)


def do_plateau():
    plan = json.loads((RAW / "plan.json").read_text(encoding="utf-8"))
    uniq = {}
    for name in CITY:
        for it in plan["plan"].get(name, []):
            rel = f"{it['code']}/" + urllib.parse.urlparse(it["url"]).path.split("/", 5)[-1].replace("/", "_")
            uniq[it["url"]] = {**it, "file": rel, "station": name}
    with cf.ThreadPoolExecutor(6) as ex:
        sizes = list(ex.map(lambda it: fetch_bin(it["url"], RAW / it["file"]), uniq.values()))
    per = {}
    for name in CITY:
        per[name] = [uniq[it["url"]]["file"] for it in plan["plan"].get(name, [])]
    leaves = {}
    for code in {it["code"] for it in uniq.values()}:
        var = plan["variant"][code]
        f = RAW / "tilesets" / (f"{code}.leaves.json" if var == "bldg-lod2-notexture-latest" else f"{code}.{var}.leaves.json")
        for lf in json.loads(f.read_text(encoding="utf-8")):
            leaves[lf["url"]] = lf
    tiles = [{**leaves[u], "ward": it["code"], "variant": it["variant"], "file": it["file"]} for u, it in uniq.items()]
    (RAW / "manifest.json").write_text(json.dumps({"tiles": tiles, "stations": per}, ensure_ascii=False), encoding="utf-8")
    print(f"PLATEAU: {len(uniq)} 枚 / {sum(x for x in sizes if x > 0) / 1e6:.0f} MB / 失敗 {sum(1 for x in sizes if x < 0)}", flush=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    what = sys.argv[1:] or ["dem", "plateau", "osm"]
    for w in what:
        {"osm": do_osm, "dem": do_dem, "plateau": do_plateau}[w]()
