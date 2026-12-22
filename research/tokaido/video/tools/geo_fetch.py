"""PLATEAU 配信サービスの建築物 3D Tiles（LOD2・テクスチャなし・最新年度）から、対象駅の周辺の葉タイルだけを取得する。

  python tools/geo_fetch.py --plan     # 取得するタイル数と合計サイズの見積もり（タイル一覧 tileset.json だけ取得）
  python tools/geo_fetch.py            # ダウンロード（取得済みはスキップ）
保存先: geo_raw/（git 管理外）。geo_raw/manifest.json に 駅 → タイル の対応を書く。
出典: 国土交通省 Project PLATEAU（https://www.mlit.go.jp/plateau/）
"""
import argparse
import concurrent.futures as cf
import json
import math
import sys
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "geo_raw"
RADIUS = 700.0
TARGETS = ["大崎", "秋葉原", "日暮里", "品川", "新大久保", "東京", "大塚", "有楽町", "渋谷"]
WARDS = {"13101": "千代田区", "13102": "中央区", "13103": "港区", "13104": "新宿区", "13105": "文京区", "13106": "台東区",
         "13109": "品川区", "13110": "目黒区", "13113": "渋谷区", "13116": "豊島区", "13117": "北区", "13118": "荒川区"}
UA = {"User-Agent": "Mozilla/5.0 (data fetch script)"}


def get(url, binary=False, tries=4):
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as r:
                data = r.read()
            return data if binary else json.loads(data.decode("utf-8"))
        except Exception as e:  # noqa
            if i == tries - 1:
                raise
    return None


def stations():
    src = (ROOT / "graphics" / "stations.js").read_text(encoding="utf-8")
    return {s["name"]: s for s in json.loads(src[src.index("["):src.rindex("]") + 1])}


def dist_to_region(lat, lon, region):
    w, s, e, n = (math.degrees(v) for v in region[:4])
    plat, plon = min(max(lat, s), n), min(max(lon, w), e)
    dy = (plat - lat) * 111320.0
    dx = (plon - lon) * 111320.0 * math.cos(math.radians(lat))
    return math.hypot(dx, dy)


def mat_mul(a, b):  # 4x4 列優先
    return [sum(a[k * 4 + r] * b[c * 4 + k] for k in range(4)) for c in range(4) for r in range(4)]


IDENT = [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]


def walk(tile, base, xf, out, version):
    xf = mat_mul(xf, tile["transform"]) if "transform" in tile else xf
    content = tile.get("content") or {}
    uri = content.get("uri") or content.get("url")
    kids = tile.get("children") or []
    if uri and uri.lower().split("?")[0].endswith(".json"):
        url = urllib.parse.urljoin(base, uri)
        sub = get(url)
        walk(sub["root"], url, xf, out, sub["asset"].get("version", version))
        return
    if uri and not kids:
        region = tile["boundingVolume"].get("region")
        out.append({"url": urllib.parse.urljoin(base, uri), "region": region, "box": tile["boundingVolume"].get("box"),
                    "transform": xf, "version": version})
    for k in kids:
        walk(k, base, xf, out, version)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--plan", action="store_true")
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    st = stations()
    (RAW / "tilesets").mkdir(parents=True, exist_ok=True)
    picked, per_station = {}, {n: [] for n in TARGETS}
    for code, ward in WARDS.items():
        cache = RAW / "tilesets" / f"{code}.leaves.json"
        if cache.exists():
            leaves = json.loads(cache.read_text(encoding="utf-8"))
        else:
            top_url = f"https://api.plateauview.mlit.go.jp/datacatalog/3dtiles/{code}-bldg-lod2-notexture-latest/tileset.json"
            top = get(top_url)
            leaves = []
            walk(top["root"], top_url, IDENT, leaves, top["asset"].get("version", "1.0"))
            cache.write_text(json.dumps(leaves), encoding="utf-8")
        n_hit = 0
        for lf in leaves:
            if not lf["region"]:
                continue
            for name in TARGETS:
                if dist_to_region(st[name]["lat"], st[name]["lon"], lf["region"]) <= RADIUS:
                    key = lf["url"]
                    if key not in picked:
                        rel = f"{code}/" + urllib.parse.urlparse(key).path.split("/", 5)[-1].replace("/", "_")
                        picked[key] = {**lf, "ward": code, "file": rel}
                        n_hit += 1
                    per_station[name].append(picked[key]["file"])
        print(f"{ward}({code}): 葉タイル {len(leaves)} 枚 / 対象 {n_hit} 枚 / 3D Tiles {leaves[0]['version'] if leaves else '?'}")
    for name in TARGETS:
        print(f"  {name}: {len(per_station[name])} 枚")
    items = list(picked.values())

    def size(it):
        req = urllib.request.Request(it["url"], method="HEAD", headers=UA)
        with urllib.request.urlopen(req, timeout=60) as r:
            return int(r.headers.get("Content-Length") or 0)

    def fetch(it):
        p = RAW / it["file"]
        if p.exists() and p.stat().st_size > 0:
            return p.stat().st_size
        p.parent.mkdir(parents=True, exist_ok=True)
        data = get(it["url"], binary=True)
        tmp = p.with_suffix(p.suffix + ".part")
        tmp.write_bytes(data)
        tmp.replace(p)
        return len(data)

    with cf.ThreadPoolExecutor(8) as ex:
        sizes = list(ex.map(size if a.plan else fetch, items))
    print(f"{'見積もり' if a.plan else '取得済み'}: {len(items)} ファイル / {sum(sizes) / 1e6:.0f} MB")
    (RAW / "manifest.json").write_text(json.dumps({"radius_m": RADIUS, "tiles": items, "stations": per_station}, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()
