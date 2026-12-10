"""timing.json を短くする：行（場面）を消す・行を字幕の切れ目で切る → うしろを前へ詰める。
元の timing.json は timing_full.json に残し、いつもそこから作り直す（声は作り直さない）。
usage: python3 trim_timing.py <ep のフォルダ> '<json: {"drop": [...], "cut": {"場面": 字幕の番号}}>'
- drop：消す場面
- cut：その場面の声を、字幕 k 番の直前で切る（k 番から後ろの字幕も消す）"""
import json
import os
import shutil
import sys
import wave

import numpy as np

ep, cfg = sys.argv[1], json.loads(sys.argv[2])
vd = os.path.join(ep, "voice")
full = os.path.join(vd, "timing_full.json")
if not os.path.exists(full):
    shutil.copy(os.path.join(vd, "timing.json"), full)
T = json.load(open(full))
L = T["lines"]
slots = [(L[i + 1]["start"] if i + 1 < len(L) else T["total"]) - L[i]["start"] for i in range(len(L))]
pairs = list(zip(L, slots))
if cfg.get("order"):                       # 場面の順番を入れかえる（声と画はそのまま、時刻だけ詰め直す）
    pos = {sc: i for i, sc in enumerate(cfg["order"])}
    pairs.sort(key=lambda p: pos.get(p[0]["scene"], 10 ** 6 + L.index(p[0])))
out, t = [], L[0]["start"]
for l, slot in pairs:
    if l["scene"] in cfg.get("drop", []):
        continue
    l = dict(l)
    sh = t - l["start"]
    k = cfg.get("cut", {}).get(l["scene"])
    if k is not None:
        tcut = l["caps"][k]["t"] - l["start"] - 0.06          # 声の中の秒
        rest = slot - l["dur"]                                # 行のあとの間（そのまま）
        with wave.open(l["wav"]) as w:
            sr, n = w.getframerate(), w.getnframes()
            x = np.frombuffer(w.readframes(n), np.int16).astype(np.float32)
            ch, sw = w.getnchannels(), w.getsampwidth()
        off = l.get("voice_offset", 0.0)
        m = max(0, int((tcut - off) * sr)) * ch
        y = x[:m].copy()
        f = min(len(y), int(0.08 * sr) * ch)
        if f:
            y[-f:] *= np.linspace(1, 0, f)
        p = os.path.splitext(l["wav"])[0] + "_cut.wav"
        with wave.open(p, "wb") as w:
            w.setnchannels(ch); w.setsampwidth(sw); w.setframerate(sr)
            w.writeframes(y.astype(np.int16).tobytes())
        l["wav"] = p
        l["caps"] = l["caps"][:k]
        l["dur"] = tcut
        slot = tcut + rest
    l["start"] = round(l["start"] + sh, 3)
    l["caps"] = [dict(c, t=round(c["t"] + sh, 3)) for c in l["caps"]]
    out.append(l)
    t += slot
T2 = dict(T, lines=out, total=round(t, 3))
json.dump(T2, open(os.path.join(vd, "timing.json"), "w"), ensure_ascii=False, indent=1)
print("total", T2["total"], [l["scene"] for l in out])
