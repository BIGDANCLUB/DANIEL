"""参考5本の特徴が、うちの動画でも再生数と関係しているか（公開3日以上の話だけ）"""
import json, statistics as st
from pathlib import Path
import numpy as np
T = json.load(open("../table.json" if Path("../table.json").exists() else "table.json")); R = Path(__file__).resolve().parents[2]; S = json.load(open(Path(__file__).resolve().parents[1] / "studio_2026-12-31.json")); rows = []
for e, t in T.items():
    if t["日数"] < 3: continue
    d = R / ("draft4_r3" if e == "1" else f"dm{int(e):03d}/film"); L = sorted(json.load(open(d / "timing.json")), key=lambda x: x["start"])
    if e == "1": c = json.load(open(d / "cuts.json")); c = c if isinstance(c, list) else c.get("cuts", []); c = [0, *[x for x in c if x > 0]]; C = np.diff(c)
    else: C = np.array([s["end"] - s["start"] for s in json.load(open(d / "shots.json"))])
    g, m = [], 0
    for a, b in zip(L, L[1:]): m = max(m, a["end"]); g.append(b["start"] - m)
    rows.append(dict(話=e, 再生=t["再生"], 視聴率=S.get(e, {}).get("平均視聴率"), 間06=sum(x >= .6 for x in g), 最長の間=round(max(g), 2), 声の割合=t["声の割合"], セリフ数=t["セリフ数"], 平均カット=round(float(C.mean()), 2), カットのばらつき=round(float(C.std() / C.mean()), 2), 長いカット=int((C >= 1.5).sum()), 場所=t["場面数"], 人数=t["しゃべる人数"], first=" / ".join((l.get("text") or l.get("caption") or "") for l in L[:2]), last=" / ".join((l.get("text") or l.get("caption") or "") for l in L[-3:])))
def rank(v): v = np.asarray(v, float); return np.array([(v < x).sum() + ((v == x).sum() - 1) / 2 for x in v])
def rho(a, b):      # 順位の関係の強さと、偶然で出る割合（並べかえ1万回）
    a, b = rank(a), rank(b); c = np.corrcoef(a, b)[0, 1]; g = np.random.default_rng(1); q = np.mean([abs(np.corrcoef(a, g.permutation(b))[0, 1]) >= abs(c) - 1e-9 for _ in range(10000)]); return f"{c:+.2f}(偶然 {q:.2f})"
rows.sort(key=lambda r: -r["再生"])
for k in ("間06", "最長の間", "声の割合", "セリフ数", "平均カット", "カットのばらつき", "長いカット", "場所", "人数"):
    v = [r[k] for r in rows]; W = [r for r in rows if r["視聴率"]]; n = 6; print(f"{k}: 再生と {rho(v, [r['再生'] for r in rows])}  視聴率と {rho([r[k] for r in W], [r['視聴率'] for r in W])}  上位6本 {np.mean(v[:n]):.2f} 下位6本 {np.mean(v[-n:]):.2f}")
for r in rows: print(r["話"], r["再生"], r["視聴率"], "間", r["間06"], r["最長の間"], "｜", r["first"], "…", r["last"])
