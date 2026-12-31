"""The buried streams of Shibuya, traced along the valley floor in the elevation data.  FILM=<shibuya folder> python3 rivers.py -> web/rivers.js
Only the anchor points are placed by hand (old course of the Shibuya River and the Udagawa); between them the line follows the lowest ground."""
import heapq, json, os, sys
import numpy as np
from scipy import ndimage
HERE = os.path.dirname(os.path.abspath(__file__)); B = HERE + '/shibuya/build/'; P = json.load(open(B + 'scene.json'))['patches']['mid']
H = np.fromfile(B + P['heights'], np.float32).reshape(P['gh'], P['gw']); x0, z0, x1, z1 = P['rect']; H = ndimage.gaussian_filter(H, .8)
ij = lambda x, z: (int(round((z - z0) / (z1 - z0) * (P['gh'] - 1))), int(round((x - x0) / (x1 - x0) * (P['gw'] - 1)))); xz = lambda i, j: (x0 + j / (P['gw'] - 1) * (x1 - x0), z0 + i / (P['gh'] - 1) * (z1 - z0))
def leg(a, b):
    a, b = ij(*a), ij(*b); D = {a: 0}; prev = {}; q = [(0, a)]; base = min(H[a], H[b])
    while q:
        d, n = heapq.heappop(q)
        if n == b: break
        if d > D[n]: continue
        for di in (-1, 0, 1):
            for dj in (-1, 0, 1):
                m = (n[0] + di, n[1] + dj)
                if m == n or not (0 <= m[0] < H.shape[0] and 0 <= m[1] < H.shape[1]): continue
                c = d + np.hypot(di, dj) * (1 + max(0, H[m] - base) ** 1.6 * .25)
                if c < D.get(m, 1e18): D[m] = c; prev[m] = n; heapq.heappush(q, (c, m))
    o = [b]
    while o[-1] != a: o.append(prev[o[-1]])
    return [xz(*n) for n in o[::-1]]
def trace(A):
    p = [q for a, b in zip(A, A[1:]) for q in leg(a, b)]; p = np.array(p); p = np.stack([ndimage.gaussian_filter1d(p[:, k], 2.5, mode='nearest') for k in (0, 1)], 1); return [[round(float(x)), round(float(z))] for x, z in p[::2]]
R = dict(shibuya=trace([(560, -1000), (330, -430), (150, -40), (226, 262), (480, 610)]), udagawa=trace([(-560, -620), (-250, -260), (150, -40)]))
open(HERE + '/web/rivers.js', 'w').write('// written by rivers.py: the old streams, traced along the valley floor\nexport const RIVERS = ' + json.dumps(R) + ';\n'); print({k: (len(v), v[0], v[len(v) // 2], v[-1]) for k, v in R.items()})
