"""前髪のすき間の細い毛を外す（車の中で小さく映ると、眉間のしわに見えて怒った顔になるため・2026-12-30）。
髪の「つながった部品」のうち、おでこの前にある細い物だけ、三角形を消す（点は残す）。python3 fringe.py で一覧。"""
import json, struct, numpy as np
def parts(g, b):
    def A(i, t, c):
        a = g['accessors'][i]; v = g['bufferViews'][a['bufferView']]; o = v.get('byteOffset', 0) + a.get('byteOffset', 0); return o, np.frombuffer(bytes(b[o:o + a['count'] * c * np.dtype(t).itemsize]), t)
    for m in g['meshes']:
        for p in m['primitives']:
            P = A(p['attributes']['POSITION'], '<f4', 3)[1].reshape(-1, 3); T = {5123: '<u2', 5125: '<u4'}[g['accessors'][p['indices']]['componentType']]; o, I = A(p['indices'], T, 1); I = I.reshape(-1, 3)
            k = np.unique(np.round(P * 2e5).astype(int), axis=0, return_inverse=True)[1].ravel(); f = np.arange(k.max() + 1); E = k[I]
            for _ in range(200):
                m0 = f[E].min(1); old = f.copy()
                for c in range(3): np.minimum.at(f, E[:, c], m0)
                f = f[f]
                if (f == old).all(): break
            R = f[k]
            for c in np.unique(R): yield m, p, P[R == c], I, R, c, o, T
def thin(q):
    lo, hi = q.min(0), q.max(0)
    if not (hi[2] > .065 and lo[1] > 1.47 and hi[1] < 1.625 and abs(q[:, 0].mean()) < .055): return None
    return float(np.median([np.ptp(q[abs(q[:, 1] - y) < .004][:, 0]) if (abs(q[:, 1] - y) < .004).any() else 0 for y in np.linspace(lo[1] + .01, hi[1] - .01, 7)]))
def apply(g, b):
    b = bytearray(b); n = 0
    for m, p, q, I, R, c, o, T in parts(g, bytes(b)):
        w = thin(q)
        if w is None or len(q) > 200: continue
        J = np.flatnonzero(R[I[:, 0]] == c); n += 1
        for j in J: a = o + int(j) * 3 * np.dtype(T).itemsize; b[a:a + 3 * np.dtype(T).itemsize] = np.full(3, I[j, 0], T).tobytes()
    print('前髪のすき間の細い毛を外した', n, '本'); return bytes(b)
if __name__ == '__main__':
    d = open('../hair/hair.glb', 'rb').read(); n = struct.unpack('<I', d[12:16])[0]; g = json.loads(d[20:20 + n])
    for m, p, q, *_ in parts(g, d[28 + n:]):
        w = thin(q)
        if w is not None: print(m.get('name'), len(q), '点 x', q[:, 0].min().round(3), q[:, 0].max().round(3), 'y', q[:, 1].min().round(3), q[:, 1].max().round(3), '幅', round(w * 1000, 1), 'mm')
