"""東海道線（東京〜熱海）の駅の位置と線路の形を OpenStreetMap（Overpass API）から取得する（小さな問い合わせだけ）。
  python tools/tk_route_fetch.py → geo_raw/osm_base/stations.json, route.json（取得済みは飛ばす）
出典: © OpenStreetMap contributors（ODbL）"""
import json, sys, time, urllib.parse, urllib.request
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "geo_raw" / "osm_base"
API = ["https://overpass-api.de/api/interpreter", "https://overpass.kumi.systems/api/interpreter", "https://overpass.private.coffee/api/interpreter",
       "https://maps.mail.ru/osm/tools/overpass/api/interpreter"]
NAMES = "東京 新橋 品川 川崎 横浜 戸塚 大船 藤沢 辻堂 茅ケ崎 茅ヶ崎 平塚 大磯 二宮 国府津 鴨宮 小田原 早川 根府川 真鶴 湯河原 熱海".split()
BB = "(35.05,139.02,35.72,139.80)"


def query(q, tries=40):
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(API[i % len(API)], data=urllib.parse.urlencode({"data": q}).encode(),
                                         headers={"User-Agent": "station-map-video-script/1.0"})
            with urllib.request.urlopen(req, timeout=90) as r:
                return json.loads(r.read().decode("utf-8"))
        except Exception as e:  # noqa
            last = e
            print("  再試行", i + 1, type(e).__name__, flush=True)
            time.sleep(min(40, 5 + 3 * i))
    raise RuntimeError(f"Overpass に接続できません: {last}")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    OUT.mkdir(parents=True, exist_ok=True)
    rx = "|".join(NAMES)
    Q = {
        "stations": f'[out:json][timeout:120];(nwr["railway"~"^(station|halt)$"]["name"~"^({rx})$"]{BB};);out tags center;',
        # 東海道線（東京〜熱海）の列車の経路。名前に「東海道」を含む train ルートのうち、対象範囲のもの
        "route": f'[out:json][timeout:180];rel["type"="route"]["route"="train"]["name"~"東海道線|東海道本線|上野東京ライン"]{BB};out tags;way(r)["railway"="rail"]{BB};out tags geom;',
    }
    for key, q in Q.items():
        dest = OUT / f"{key}.json"
        if dest.exists():
            print(key, "取得済み"); continue
        r = query(q)
        dest.write_text(json.dumps(r["elements"], ensure_ascii=False), encoding="utf-8")
        print(key, len(r["elements"]), "件", f"{dest.stat().st_size / 1e6:.2f}MB", flush=True)
        time.sleep(5)


main()
