"""各場面の代表コマを撮って一覧にする。使い方: contact.py 割合... （例 .12 .35 .6 .95）。2 本に分けて並行して撮る。"""
import json, subprocess, sys
from pathlib import Path
import cv2, numpy as np
R = Path(__file__).resolve().parent.parent
tl = json.loads((R / "out/timeline.json").read_text(encoding="utf-8"))
fr = [float(a) for a in sys.argv[1:]]
rows = [[round(s["start"] + f * (s["end"] - s["start"]), 1) for f in fr] for s in tl["scenes"]]
T = sorted({t for r in rows for t in r}); h = len(T) // 2
ps = [subprocess.Popen([sys.executable, str(R / "tools/render.py"), "--still", *map(str, q)], stdout=subprocess.DEVNULL) for q in (T[:h], T[h:])]
assert [p.wait() for p in ps] == [0, 0]
im = lambda t: cv2.resize(cv2.imread(str(R / f"out/stills/t_{t:07.2f}.png")), (960, 540), interpolation=cv2.INTER_AREA)
for k in range(0, len(rows), 6):
    cv2.imwrite(str(R / f"out/review_me/c_{k//6}.jpg"), np.vstack([np.hstack([im(t) for t in r]) for r in rows[k:k + 6]]), [cv2.IMWRITE_JPEG_QUALITY, 85])
