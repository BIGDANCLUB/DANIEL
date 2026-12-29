"""オチの叫びの選び方：長さ・最後の上がり（29だけ）を測り、Gemini に読み・自然さ・勢いを聞く。"""
import glob, os, re, sys, json, subprocess
import numpy as np, pyworld as pw
from concurrent.futures import ThreadPoolExecutor
S = '/tmp/claude-0/s/472038201879/scratchpad/judge9.py'; T = {'24': '3万5千円！？', '24b': '合わせて、4万4千円！？', '28': '300円ケチっただけなのに！', '29': '下の道なら175円なのにぃ〜！'}
def m(f):
    n = os.path.basename(f).split('_')[0]; x = np.frombuffer(subprocess.check_output(['ffmpeg', '-v', 'error', '-i', f, '-ar', '24000', '-ac', '1', '-f', 's16le', '-']), '<i2') / 32768.; e = np.abs(x) > .03 * np.abs(x).max(); i = np.flatnonzero(e); x = x[i[0]:i[-1]].astype(float)
    f0, t = pw.harvest(x, 24000, 90, 900, 10.); v = f0 > 0; L = 12 * np.log2(np.where(v, f0, 1) / 100); k = L[v]; tail = L[len(L) * 2 // 3:][v[len(L) * 2 // 3:]]; q = max(3, len(tail) // 4); rise = float(np.median(tail[-q:]) - np.median(tail[:q])) if len(tail) > 8 else 0
    return n, f, round(len(x) / 24000, 2), round(rise, 1), round(float(np.percentile(k, 95)), 1)
def h(r):
    n, f, *_ = r; extra = '最後の「なのにぃ〜」が、声が裏返りながら上へはね上がって終わっているか（上がり 0〜10）も。' if n == '29' else ''
    try: o = subprocess.run(['python3', S, f, f'コメディのオチの絶叫「{T[n]}」です。聞こえた言葉を書き、①読みの正しさ②叫びの勢いとおかしさ③自然さ（電子音っぽさ・ぶつ切りがない）を10点満点で。{extra} 1行で短く。'], capture_output=True, text=True, timeout=50).stdout.strip().replace('\n', ' ')[:170]
    except Exception as e: o = 'x'
    return r, o
F = sorted(f for f in glob.glob('takes/*_[ef]?.wav') if not sys.argv[1:] or os.path.basename(f).split('_')[0] in sys.argv[1:])
with ThreadPoolExecutor(4) as ex: R = list(ex.map(m, F))
with ThreadPoolExecutor(12) as ex:
    for r, o in ex.map(h, sorted(R)): print(r[0], os.path.basename(r[1])[-6:-4], r[2], '秒 上がり', r[3], '高さ', r[4], '|', o)
