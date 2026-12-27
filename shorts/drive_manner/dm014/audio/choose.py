"""選んだ録音 → pick.json。1秒に7拍より早い録音は、少しだけ（最大12%）ゆっくりにする。 choose.py"""
import json, re
from polish import load, tight, R
S = json.load(open('s2.json')); K = json.load(open('accent_kana.json')); P = {}; tot = 0
for m in json.load(open('lines.json')):
    n = m['n']; src = f"{n}_{m['who']}_{S[n]}"; x = load(f'takes/{src}.wav'); d = len(tight(x)) / R; b = len(re.sub(r'[^ァ-ヴー]', '', re.sub('[ァィゥェォャュョ]', '', K[n]))); r = b / (len(tight(x, .02)) / R); k = max(.88, min(1, 7.0 / r)) if b > 4 else 1
    P[n.lstrip('0')] = [src, 1, 0, round(d / k, 3)]; tot += d / k; print(n, S[n], round(r, 1), round(k, 2), round(d / k, 2), end=' / ')
json.dump(P, open('pick.json', 'w'), ensure_ascii=False, indent=1); print('\n合計', round(tot, 1), '本数', len(P))
