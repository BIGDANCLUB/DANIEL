"""OpenStreetMap（Overpass API）から、対象駅の周辺の線路と、台本に出てくるビルの外形を取得する。

  python tools/geo_osm.py            # 9 駅ぶん（取得済みはスキップ）→ geo_raw/osm/<slug>.json
出典: © OpenStreetMap contributors（ODbL） https://www.openstreetmap.org/copyright
"""
import json
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "geo_raw" / "osm"
ENDPOINTS = ["https://overpass-api.de/api/interpreter", "https://overpass.kumi.systems/api/interpreter",
             "https://overpass.private.coffee/api/interpreter"]
ROUTES = {"yamanote": "山手線", "rinkai": "りんかい線", "saikyo": "埼京線", "shonan-shinjuku": "湘南新宿ライン",
          "tx": "つくばエクスプレス", "toneri": "舎人ライナー", "keisei": "京成|スカイライナー|成田スカイアクセス",
          "toyoko": "東横線", "fukutoshin": "副都心線", "ueno-tokyo": "上野東京ライン", "shinkansen": "東海道新幹線"}
LANDMARKS = {
    "大崎": "ThinkPark|シンクパーク|NBF大崎|ソニーシティ|ゲートシティ大崎",
    "秋葉原": "ヨドバシ|UDX|秋葉原ダイビル",
    "日暮里": "ステーションガーデンタワー|ステーションポートタワー|ステーションプラザタワー",
    "品川": "品川インターシティ|グランドコモンズ|品川イーストワンタワー|太陽生命品川ビル|三菱重工|キヤノン|品川グランドセントラルタワー",
    "東京": "丸の内駅舎|丸の内ビルディング|新丸の内ビルディング|JPタワー|KITTE|グラントウキョウ|東京駅",
    "大塚": "アトレヴィ|大塚南口ビル|OMO5|星野リゾート",
    "有楽町": "東京交通会館|有楽町マリオン|有楽町イトシア|東京国際フォーラム",
    "渋谷": "渋谷ヒカリエ|渋谷スクランブルスクエア|渋谷ストリーム|渋谷マークシティ",
    "新大久保": "",
}


def query(q):
    last = None
    for i in range(9):
        url = ENDPOINTS[i % len(ENDPOINTS)]
        try:
            req = urllib.request.Request(url, data=urllib.parse.urlencode({"data": q}).encode(),
                                         headers={"User-Agent": "station-map-video-script/1.0"})
            with urllib.request.urlopen(req, timeout=240) as r:
                return json.loads(r.read().decode("utf-8"))
        except Exception as e:  # noqa
            last = e
            time.sleep(4 + 3 * i)
    raise RuntimeError(f"Overpass に接続できません: {last}")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    src = (ROOT / "graphics" / "stations.js").read_text(encoding="utf-8")
    st = {s["name"]: s for s in json.loads(src[src.index("["):src.rindex("]") + 1])}
    OUT.mkdir(parents=True, exist_ok=True)
    for name, pat in LANDMARKS.items():
        s = st[name]
        dest = OUT / f"{s['slug']}.json"
        if dest.exists():
            print(name, "取得済み")
            continue
        a = f"(around:950,{s['lat']},{s['lon']})"
        q = f'[out:json][timeout:180];\nway["railway"~"^(rail|subway|light_rail|monorail)$"]{a}->.w;\n.w out tags geom;\n'
        for key, rx in ROUTES.items():
            q += f'rel(bw.w)["type"="route"]["name"~"{rx}"]->.r; way(r.r)->.x; way.x.w; convert rt ::id=id(), route="{key}"; out;\n'
        rails = query(q)
        marks = {"elements": []}
        if pat:
            marks = query(f'[out:json][timeout:120];\nwr["name"~"{pat}"]["building"]{a};\nout tags geom;\n')
        dest.write_text(json.dumps({"rails": rails["elements"], "landmarks": marks["elements"]}, ensure_ascii=False), encoding="utf-8")
        ways = [e for e in rails["elements"] if e["type"] == "way"]
        tagged = {}
        for e in rails["elements"]:
            if e["type"] == "rt":
                tagged.setdefault(e["tags"]["route"], 0)
                tagged[e["tags"]["route"]] += 1
        print(f"{name}: 線路 {len(ways)} 本 / 路線別 {tagged} / ビル {[e['tags'].get('name') for e in marks['elements']]}")
        time.sleep(3)


if __name__ == "__main__":
    main()
