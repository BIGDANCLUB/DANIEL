"""Takes the blue air light and the pale veil out of the national photos of Noshiro and of the Yuki valley (in place; originals kept in build/orig).
  python3 photo_tone.py"""
import sys, os, glob, shutil
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + '/../../03-yourname/3d')
import numpy as np
from PIL import Image
import tone
lin = lambda M: (M.astype(np.float32) / 255) ** 2.2
JOBS = {'noshiro': ['near', 'mid', 'ring'], 'hiroshima': ['yuki', 'midy', 'ishida', 'green', 'mid', 'ring']}
GOAL = {'yuki': (.076, .090, .080), 'midy': (.050, .058, .038), 'near': (.122, .131, .117), ('noshiro', 'mid'): (.108, .124, .094), ('noshiro', 'ring'): (.088, .107, .072)}                         # median linear colour to aim at
for r, names in JOBS.items():
    B = f'{HERE}/{r}/build'; os.makedirs(B + '/orig', exist_ok=True)
    for n in names:
        F = sorted(glob.glob(f'{B}/tex_{n}_*.jpg'))
        for f in F:
            o = f'{B}/orig/{os.path.basename(f)}'
            if not os.path.exists(o): shutil.copy(f, o)
        A = [np.asarray(Image.open(f'{B}/orig/{os.path.basename(f)}').convert('RGB')) for f in F]; S = np.concatenate([lin(a[::9, ::9]).reshape(-1, 3) for a in A])
        lo, med = np.percentile(S, 1.0, 0), np.median(S, 0); hi = np.percentile(S, 98, 0); print(r, n, len(F), 'dark', lo.round(3), 'median', med.round(3), 'light', hi.round(3), flush=True)
        goal = GOAL.get((r, n)) or (GOAL.get(n) if n != 'mid' and n != 'ring' else None)
        if not goal: continue
        k = .85; black = lo * k
        gain = np.array(goal) / np.maximum(med - black, .004)
        for f, a in zip(F, A): Image.fromarray(tone.balance(a, black, gain)).save(f, quality=93)
        print('   black', black.round(3), 'gain', gain.round(2))
