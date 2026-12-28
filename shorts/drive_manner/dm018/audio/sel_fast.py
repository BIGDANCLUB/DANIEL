"""早口の解説の選び方：正しい高低（accfix）＋もとの読みの速さ＋間の少なさ → 上位4本を Gemini に聞かせて1本に。 sel_fast.py 番号..."""
import sys, glob; N = sys.argv[1:]; sys.argv = ['x']; sys.path.insert(0, '.')
from selx import one, hear, norm, YOMI, T
from polish import load, tight, R
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
def go(f):
    a = one(f); x = load(f); raw = len(tight(x, 1.0, 999)) / R; return a + (round(raw, 2), round(raw - len(tight(x, .035, 6)) / R, 2))
if __name__ == '__main__':
    F = [f for n in N for f in sorted(glob.glob(f'takes/{n}_{T[n]["who"]}_r[fwx]?.wav'))]
    with ProcessPoolExecutor(2) as ex: S = list(ex.map(go, F))
    fit = lambda s: s[2] + s[3] + .30 * min(9, s[4]) - 1.0 * s[7]; top = [a for n in N for a in sorted([s for s in S if s[0] == n], key=lambda s: -fit(s))[:4]]
    with ThreadPoolExecutor(12) as ex: H = list(ex.map(lambda a: hear(a[:6]), top))
    for n in N:
        O = []
        for a, (_, d) in zip(top, H):
            if a[0] != n: continue
            ok = norm(d.get('kana') or '') == norm(YOMI[n.lstrip('0')]); O.append((fit(a) - (0 if ok else 1.5) + .30 * (float(d.get('acc') or 0) + float(d.get('clear') or 0)), a, d, ok))
        O.sort(key=lambda o: -o[0]); print(n, T[n]['text'])
        for q, a, d, ok in O[:3]: print(f"   {a[1].split('_')[-1][:-4]} 高低{a[2]:+.2f}/{a[3]:+.2f} 速さ{a[4]} {a[6]}s 間{a[7]} {'○' if ok else '✕'} {d.get('kana')} | {d.get('acc')} {d.get('clear')} {d.get('nat')} {str(d.get('bad') or '')[:36]}")
