"""駅前の 3D 場面に出す名札の候補（名前つきの建物・施設）を OpenStreetMap から取る。
python tools/geo_named.py → geo_raw/osm_named/<slug>.json（取得済みは飛ばす）"""
import json, sys, time, urllib.parse, urllib.request
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "geo_raw" / "osm_named"
SLUGS = ["shibuya", "osaki", "akihabara", "nippori", "shinagawa", "shin-okubo", "tokyo", "otsuka", "yurakucho"]
API = ["https://overpass-api.de/api/interpreter", "https://overpass.kumi.systems/api/interpreter",
       "https://overpass.private.coffee/api/interpreter"]

def query(q):
    last = None
    for i in range(15):
        try:
            req = urllib.request.Request(API[i % len(API)], data=urllib.parse.urlencode({"data": q}).encode(),
                                         headers={"User-Agent": "station-map-labels/1.0"})
            with urllib.request.urlopen(req, timeout=120) as r:
                return json.loads(r.read().decode("utf-8"))
        except Exception as e:  # noqa
            last = e; time.sleep(min(60, 6 + 6 * i))
    raise RuntimeError(f"Overpass に接続できません: {last}")

def main():
    sys.stdout.reconfigure(encoding="utf-8")
    src = (ROOT / "graphics" / "stations.js").read_text(encoding="utf-8")
    st = {s["slug"]: s for s in json.loads(src[src.index("["):src.rindex("]") + 1]) if s.get("slug")}
    OUT.mkdir(parents=True, exist_ok=True)
    for slug in SLUGS:
        dest = OUT / f"{slug}.json"
        if dest.exists(): print(slug, "取得済み"); continue
        s = st[slug]; a = f"(around:600,{s['lat']},{s['lon']})"
        q = ("[out:json][timeout:90];\n(\n"
             f'  nwr["building"]["name"]{a};\n'
             f'  nwr["tourism"~"^(museum|attraction|hotel|gallery)$"]["name"]{a};\n'
             f'  nwr["amenity"~"^(place_of_worship|theatre|library|townhall|university|cinema|hospital)$"]["name"]{a};\n'
             f'  nwr["shop"~"^(mall|department_store|electronics)$"]["name"]{a};\n'
             f'  nwr["leisure"~"^(park|garden|stadium)$"]["name"]{a};\n'
             ");\nout tags center;\n")
        d = query(q)
        dest.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
        print(slug, len(d["elements"]), "件")
        time.sleep(3)

main()
