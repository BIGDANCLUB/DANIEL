"""前髪の量を少し多く、不自然なすき間をなくす（ユーザー「前髪の量を少し多くして不自然な空白を無くして」・2026-12-30）。
①② まゆの上の三角：両どなりの束の中間の形（中心線をまぜる）を足す。
③ こめかみ：いちばん外の前髪を、頭の丸みにそって後ろへ回して足す。毛先の長さは1束ずつ変える。"""
import json, struct, numpy as np
import fringe
from neck import S, turn
MIX = [('L', .17, 1.30, -.001), ('L', .38, 1.35, .004), ('L', .60, 1.35, -.002), ('L', .82, 1.25, .003), ('R', .18, 1.25, .002), ('R', .40, 1.35, -.003), ('R', .62, 1.35, .004), ('R', .83, 1.30, .000)]     # すき間, まぜる割合, 太さ, 毛先を上げる量
SIDE = [(k, d, u) for k in (-1, 1) for d, u in ((3.5, .001), (7., .004), (10.5, .003), (14., .008))]     # 左右, 後ろへ回す角度, 毛先を上げる量
SINK = .0085                                              # 根元のほうを沈めて、横へ流れる髪の下に入れる
def apply(g, b):
    m = next(m for m in g['meshes'] if m['name'] == 'Fringe'); p = m['primitives'][0]; at = p['attributes']; C = {5126: '<f4', 5123: '<u2', 5121: 'u1', 5125: '<u4'}; W = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}
    def A(i):
        a = g['accessors'][i]; v = g['bufferViews'][a['bufferView']]; o = v.get('byteOffset', 0) + a.get('byteOffset', 0); c = W[a['type']]; assert not v.get('byteStride') or v['byteStride'] == c * np.dtype(C[a['componentType']]).itemsize; return np.frombuffer(bytes(b[o:o + a['count'] * c * np.dtype(C[a['componentType']]).itemsize]), C[a['componentType']]).reshape(-1, c)
    D = {k: A(v) for k, v in at.items()}; I = A(p['indices']).reshape(-1, 3); Q = []
    for mm, pp, q, II, R, c, *_ in fringe.parts(g, bytes(b)):
        if mm is m: k = np.flatnonzero(R == c); Q.append((q[q[:, 1].argmin()], q, k, I[R[I[:, 0]] == c]))
    def near(x, n=None):                       # y=1.56 での横の位置がいちばん近い束
        def cx(q): s = q[abs(q[:, 1] - 1.56) < .007]; return s[:, 0].mean() if len(s) else 9
        return min((r for r in Q if n is None or len(r[2]) == n), key=lambda r: abs(cx(r[1]) - x))
    G = {'L': (near(-.022, 80), near(-.013, 80)), 'R': (near(.0215, 80), near(.0335, 76))}; new = {k: [D[k]] for k in D}; J = [I]; base = len(D['POSITION'])
    def put(k, f, P, N):
        nonlocal base
        T = {**{a: D[a][k] for a in D}, 'POSITION': P.astype('<f4'), 'NORMAL': (N / np.maximum(1e-9, np.linalg.norm(N, axis=1, keepdims=True))).astype('<f4')}; u = np.full(len(D['POSITION']), -1); u[k] = np.arange(len(k)); J.append((u[f] + base)); [new[a].append(T[a]) for a in D]; base += len(k)
    def fit(P, wide, up):                      # 太さと、毛先の高さ
        P = P.copy(); y = P[:, 1]; o = np.argsort(y); c = np.array([np.average(P[:, 0], weights=np.exp(-((y - v) / .006) ** 2)) for v in y]); P[:, 0] = c + (P[:, 0] - c) * (1 + (wide - 1) * (1 - S(y, 1.575, 1.61)) * S(y, y.min(), y.min() + .02)); P[:, 1] += up * (1 - S(y, y.min(), 1.575)); return P
    def line(q):                               # 束の中心線（高さ → 横・奥行き）
        y = np.linspace(q[:, 1].min(), q[:, 1].max(), 60); w = np.exp(-((q[:, 1][None] - y[:, None]) / .006) ** 2); c = np.stack([(w * q[:, k]).sum(1) / w.sum(1) for k in (0, 2)], 1); return lambda v: np.stack([np.interp(v, y, c[:, k]) for k in (0, 1)], 1)
    for n, (s, t, wide, up) in enumerate(MIX):
        a, c = G[s]; r = a if t < .5 else c; La, Lc, Lr = line(a[1]), line(c[1]), line(r[1]); back = .0010 + .0010 * (n % 2)
        def slide(p): q = np.asarray(p, float).copy(); v = q[:, 1].copy(); d = La(v) * (1 - t) + Lc(v) * t - Lr(v); q[:, 0] += d[:, 0]; q[:, 2] += d[:, 1] - back; return q
        put(r[2], r[3], fit(slide(r[1]), wide, up), turn(slide, r[1].astype(float), D['NORMAL'][r[2]].astype(float)))
    for s, deg, up in SIDE:
        r = near(s * .061, 92 if s < 0 else 100); z0 = .010; h = np.radians(deg)
        def spin(p):
            q = np.asarray(p, float).copy(); x, y, z = q.T.copy(); w = h * (1 - S(y, 1.575, 1.628)); d = z - z0; X = abs(x) - SINK * np.sin(np.pi / 2 * min(1, deg / 7)) * S(y, 1.515, 1.550); q[:, 0] = np.sign(x) * (X * np.cos(w) + d * np.sin(w)); q[:, 2] = z0 + d * np.cos(w) - X * np.sin(w); return q
        put(r[2], r[3], fit(spin(r[1]), 1.75, up), turn(spin, r[1].astype(float), D['NORMAL'][r[2]].astype(float)))
    b = bytearray(b)
    def add(i, X):
        a = g['accessors'][i]; b.extend(b'\0' * (-len(b) % 4)); o = len(b); X = np.ascontiguousarray(X); b.extend(X.tobytes()); v = {k: w for k, w in g['bufferViews'][a['bufferView']].items() if k == 'target'}; g['bufferViews'].append({'buffer': 0, 'byteOffset': o, 'byteLength': X.nbytes, **v}); a.update(bufferView=len(g['bufferViews']) - 1, count=len(X), byteOffset=0)
        if 'min' in a: a['min'], a['max'] = np.atleast_1d(X.min(0)).tolist(), np.atleast_1d(X.max(0)).tolist()
    for k, i in at.items(): add(i, np.concatenate(new[k]))
    add(p['indices'], np.concatenate(J).astype(I.dtype).reshape(-1, 1)); print('前髪を足した', len(J) - 1, '束'); return bytes(b)
