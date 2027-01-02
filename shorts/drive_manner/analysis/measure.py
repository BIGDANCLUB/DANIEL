"""各話を、時間割のファイルから同じ方法で測る → measure.json"""
import json, re, statistics as st
from pathlib import Path
R = Path(__file__).resolve().parents[1]; out = {}
for e in [*range(1, 22), 23, 24]:
    d = R / ("draft4_r3" if e == 1 else f"dm{e:03d}/film"); T = sorted(json.loads((d / "timing.json").read_text()), key=lambda l: l["start"]); m = {}
    if e == 1:
        c = json.loads((d / "cuts.json").read_text()); c = c if isinstance(c, list) else c.get("cuts", []); c = [0, *[x for x in c if x > 0]]; S = list(zip(c, c[1:]))
    else: S = [(s["start"], s["end"]) for s in json.loads((d / "shots.json").read_text())]
    f = d / "captions.json"; C = json.loads(f.read_text()) if f.exists() else T; C = sorted((c["start"], c["end"]) for c in C if "start" in c)
    D = max(x[1] for x in S); L = [b - a for a, b in S]; part = lambda a, b: [q - p for p, q in S if a <= p < b]; n = lambda s: len(re.sub(r"[、。！？!?…「」／ 　ー〜～・]", "", s)); V = [(l["start"], l["end"], l.get("who"), n(l.get("text") or l.get("caption") or "")) for l in T]
    gap = lambda I: max((b0 - a1 for (a0, a1), (b0, b1) in zip(I, I[1:])), default=0); I = []
    for a, b, *_ in V: I = I[:-1] + [(I[-1][0], max(b, I[-1][1]))] if I and a <= I[-1][1] else I + [(a, b)]
    J = []
    for a, b in C: J = J[:-1] + [(J[-1][0], max(b, J[-1][1]))] if J and a <= J[-1][1] else J + [(a, b)]
    w = {}; [w.__setitem__(x[2], w.get(x[2], 0) + x[1] - x[0]) for x in V if x[2]]; top = max(w, key=w.get); tot = sum(w.values())
    out[e] = dict(尺=round(D, 1), カット数=len(S), 平均カット=round(st.mean(L), 2), 最長カット=round(max(L), 2), 前半カット=round(st.mean(part(0, D / 3)), 2), 中盤カット=round(st.mean(part(D / 3, 2 * D / 3)), 2), 後半カット=round(st.mean(part(2 * D / 3, D)), 2), セリフ数=len(V), 平均セリフ秒=round(st.mean(b - a for a, b, *_ in V), 2), 最長セリフ=round(max(b - a for a, b, *_ in V), 2), 文字毎秒=round(sum(x[3] for x in V) / sum(b - a for a, b, *_ in V), 1), 最初の声=round(V[0][0], 2), 声なし最長=round(gap(I), 2), 声の割合=round(sum(b - a for a, b in I) / D, 2), 字幕なし最長=round(gap(J), 2), しゃべる人数=len(w), 最も話す人=top, 最も話す人の割合=round(w[top] / tot, 2), 二人目の登場=round(next((a for a, b, q, _ in V if q and q != V[0][2]), 99), 1), 最後の声から終わり=round(D - V[-1][1], 2))
(Path(__file__).parent / "measure.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
K = list(out[2]); print("話", *K)
for e, m in out.items(): print(e, *(m[k] for k in K))
