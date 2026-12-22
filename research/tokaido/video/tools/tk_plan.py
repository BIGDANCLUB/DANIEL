"""PLATEAU の建築物 3D Tiles が、東海道線の各駅の周辺にあるかを調べ、取得する場合のタイル数と大きさを見積もる（タイル一覧と HEAD だけ。本体は取得しない）。
  python tools/tk_plan.py → geo_raw/plan.json"""
import concurrent.futures as cf, json, math, sys, time, urllib.parse, urllib.request
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "geo_raw"
UA = {"User-Agent": "Mozilla/5.0 (data fetch script)"}
CODES = {"新橋": ["13103", "13102", "13101"], "川崎": ["14131", "14132"], "横浜": ["14103", "14102"], "戸塚": ["14110"], "大船": ["14204", "14115"],
         "藤沢": ["14205"], "辻堂": ["14205", "14207"], "茅ケ崎": ["14207"], "平塚": ["14203"], "大磯": ["14341"], "二宮": ["14342"],
         "国府津": ["14206"], "鴨宮": ["14206"], "小田原": ["14206"], "早川": ["14206"], "真鶴": ["14383"], "湯河原": ["14384"], "熱海": ["22205"]}
VARIANTS = ["bldg-lod2-notexture-latest", "bldg-lod1-latest"]
RADIUS = {"平塚": 1100.0}


def get(url, method="GET", tries=25, timeout=20):
    last = None
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA, method=method), timeout=timeout) as r:
                return r.headers if method == "HEAD" else r.read()
        except urllib.error.HTTPError as e:
            if e.code in (403, 404):
                return None
            last = e
        except Exception as e:  # noqa
            last = e
        time.sleep(min(6, 1 + i))
    raise RuntimeError(f"{url}: {last}")


def mat_mul(a, b):
    return [sum(a[k * 4 + r] * b[c * 4 + k] for k in range(4)) for c in range(4) for r in range(4)]


IDENT = [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]
PENDING = []


def drain(out):
    while PENDING:
        batch = PENDING[:]
        del PENDING[:]
        with cf.ThreadPoolExecutor(8) as ex:
            subs = list(ex.map(lambda b: json.loads(get(b[0]).decode("utf-8")), batch))
        for (url, xf, version), sub in zip(batch, subs):
            walk(sub["root"], url, xf, out, sub["asset"].get("version", version))


def walk(tile, base, xf, out, version):
    xf = mat_mul(xf, tile["transform"]) if "transform" in tile else xf
    content = tile.get("content") or {}
    uri = content.get("uri") or content.get("url")
    kids = tile.get("children") or []
    if uri and uri.lower().split("?")[0].endswith(".json"):
        url = urllib.parse.urljoin(base, uri)
        PENDING.append((url, xf, version))
        return
    if uri and not kids:
        out.append({"url": urllib.parse.urljoin(base, uri), "region": tile["boundingVolume"].get("region"), "box": tile["boundingVolume"].get("box"),
                    "transform": xf, "version": version})
    for k in kids:
        walk(k, base, xf, out, version)


def dist(lat, lon, region):
    w, s, e, n = (math.degrees(v) for v in region[:4])
    plat, plon = min(max(lat, s), n), min(max(lon, w), e)
    return math.hypot((plat - lat) * 111320.0, (plon - lon) * 111320.0 * math.cos(math.radians(lat)))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    src = (ROOT / "graphics" / "stations.js").read_text(encoding="utf-8")
    st = {s["name"]: s for s in json.loads(src[src.index("["):src.rindex("]") + 1])}
    (RAW / "tilesets").mkdir(parents=True, exist_ok=True)
    leaves, variant = {}, {}
    for code in sorted({c for v in CODES.values() for c in v}):
        for var in VARIANTS:
            cache = RAW / "tilesets" / (f"{code}.leaves.json" if var == VARIANTS[0] else f"{code}.{var}.leaves.json")
            if cache.exists():
                leaves[code], variant[code] = json.loads(cache.read_text(encoding="utf-8")), var
                break
            url = f"https://api.plateauview.mlit.go.jp/datacatalog/3dtiles/{code}-{var}/tileset.json"
            body = get(url)
            if body is None:
                continue
            top = json.loads(body.decode("utf-8"))
            out = []
            walk(top["root"], url, IDENT, out, top["asset"].get("version", "1.0"))
            drain(out)
            if not out:          # 空の一覧＝その市区町村にこの種類のデータは無い
                continue
            cache.write_text(json.dumps(out), encoding="utf-8")
            leaves[code], variant[code] = out, var
            break
        print(code, variant.get(code, "なし"), len(leaves.get(code, [])), "枚", flush=True)
    plan = {}
    for name, codes in CODES.items():
        r = RADIUS.get(name, 700.0)
        items = [{"url": lf["url"], "code": c, "variant": variant[c]} for c in codes if c in leaves for lf in leaves[c] if lf["region"] and dist(st[name]["lat"], st[name]["lon"], lf["region"]) <= r]
        plan[name] = items

    def size(it):
        h = get(it["url"], method="HEAD")
        return int(h.get("Content-Length") or 0) if h else 0
    uniq = {it["url"]: it for v in plan.values() for it in v}
    with cf.ThreadPoolExecutor(6) as ex:
        for it, sz in zip(uniq.values(), ex.map(size, uniq.values())):
            it["size"] = sz
    for name, items in plan.items():
        for it in items:
            it["size"] = uniq[it["url"]]["size"]
        print(f"{name}: {len(items)} 枚 / {sum(i['size'] for i in items) / 1e6:.1f} MB / {sorted({i['variant'] for i in items})}")
    print(f"合計（重複なし）: {len(uniq)} 枚 / {sum(i['size'] for i in uniq.values()) / 1e6:.0f} MB")
    (RAW / "plan.json").write_text(json.dumps({"variant": variant, "plan": plan}, ensure_ascii=False), encoding="utf-8")


main()
