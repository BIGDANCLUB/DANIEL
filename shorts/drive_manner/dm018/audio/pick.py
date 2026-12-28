"""選んだ録音 → pick.json。解説は「早口で言い切る」（ユーザー・2026-12-28「もう２割早くして、読点を無くして言い切る」）：間を消したあとで、1秒 GOAL 拍になるように速める（最大22%）。ほかの人はそのまま。"""
import json, sys; sys.path.insert(0, '.')
from polish import load, tight, R
from accent import KANA
import re
GOAL = 9.6
beats = lambda k: len(re.sub(r'[^ァ-ヴー]', '', re.sub('[ァィゥェォャュョ]', '', k)))
sec = lambda f, n: len(tight(load(f'takes/{f}.wav'), .09 if n == '21' else .035, 6)) / R
P = json.load(open('final_takes.json')); W = {m['n']: m['who'] for m in json.load(open('lines.json'))}; out = {}
loop = 1 if P['01'] == 'ry' else min(1.22, max(1, GOAL / (beats(KANA['99']) / (sec('01_kaisetsu_loop', '01') + sec('27_kaisetsu_loop', '27')))))      # 続けて読んだ声なので、2つとも同じ倍率
for n, t in P.items():
    if n not in W: continue
    f = f'{n}_{W[n]}_{t}'
    if W[n] != 'kaisetsu' or t == 'ry': out[n.lstrip('0')] = [f, 1, 0, 0]; continue
    s = sec(f, n); r = loop if n in ('01', '27') else min(1.22, max(1, GOAL / (beats(KANA[n]) / s))); out[n.lstrip('0')] = [f, 1, 0, round(s / r, 3) if r > 1.02 else 0]; print(n, round(s, 2), '→', round(s / r, 2), round(beats(KANA[n]) / s * r, 1), '拍', round(r, 2))
json.dump(out, open('pick.json', 'w'), ensure_ascii=False, indent=0)
