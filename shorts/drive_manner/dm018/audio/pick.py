"""選んだ録音 → pick.json。解説は、1秒6.9拍より遅い時だけ少し速める（最大7%）。"""
import json, sys; sys.path.insert(0, '.')
from sel2 import one
FAST = 1.18      # ユーザー「ナレーションの話す速度上げて」（2026-12-28）：解説だけ、1秒8拍くらい。1番と27番は続けて読んだ声なので同じ倍率
P = json.load(open('final_takes.json')); W = {m['n']: m['who'] for m in json.load(open('lines.json'))}; out = {}
for n, t in P.items():
    if n not in W: continue
    f = f'{n}_{W[n]}_{t}'; _, _, a, c, v, sec = one(f'takes/{f}.wav'); r = (FAST if n in ('01', '27') else min(1.22, max(1.12, 8.0 / v))) if W[n] == 'kaisetsu' else 1; out[n.lstrip('0')] = [f, 1, 0, round(sec / r, 3) if r > 1.02 else 0]
json.dump(out, open('pick.json', 'w'), ensure_ascii=False, indent=0)
