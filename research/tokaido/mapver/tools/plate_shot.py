# 文字なしの背景（サムネイル用）。python tools/plate_shot.py 駅名:場面の頭からの秒 ...
import base64, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import render
sys.stdout.reconfigure(encoding="utf-8")
sc = {s.get("station"): s for s in json.loads((render.OUT / "timeline.json").read_text(encoding="utf-8"))["scenes"]}
url = render.serve(); ch = render.Chrome(1920, 1080)
try:
    ch.open(url + ("&" if "?" in url else "?") + "plate=1")
    for a in sys.argv[1:]:
        n, d = a.split(":"); p = render.ROOT / "art/plates" / f"{n}_{float(d):04.1f}.png"
        p.write_bytes(ch.shot(sc[n]["start"] + float(d), "png")); print(p.name)
finally:
    ch.close()
