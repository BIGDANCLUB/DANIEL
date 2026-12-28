"""選んだ録音 → pick.json。解説は、1秒6.9拍より遅い時だけ少し速める（最大7%）。"""
import json, sys; sys.path.insert(0, '.')
from sel2 import one
P = json.load(open('final_takes.json')); W = {m['n']: m['who'] for m in json.load(open('lines.json'))}; out = {}
for n, t in P.items():
    if n not in W: continue
    f = f'{n}_{W[n]}_{t}'; _, _, a, c, v, sec = one(f'takes/{f}.wav'); r = min(1.07, max(1, 6.9 / v)) if W[n] == 'kaisetsu' else 1; out[n.lstrip('0')] = [f, 1, 0, round(sec / r, 3) if r > 1.02 else 0]
TIGHT = {'1': 2.65, '8': 2.62, '10': 2.42, '13': 2.32, '23': 3.05, '28': 2.6, '29': 3.25}   # のびすぎた所だけ、少しつめる
for k, v in TIGHT.items(): out[k][3] = v
json.dump(out, open('pick.json', 'w'), ensure_ascii=False, indent=0)
