"""前髪の量を少し多く、不自然なすき間をなくす（ユーザー「前髪の量を少し多くして不自然な空白を無くして」・2026-12-30）。
①② まゆの上の三角：両どなりの束の中間の形（中心線をまぜる）を足す。
③ こめかみ：いちばん外の前髪を、頭の丸みにそって後ろへ回して足す。毛先の長さは1束ずつ変える。"""
import json, struct, numpy as np
import fringe
from neck import S, turn
MIX = [('L', .10, 1.25, .002), ('R', .92, 1.25, .002)]     # すき間, まぜる割合, 太さ, 毛先を上げる量（三角のすき間は残す。まん中まで足すとメリハリがなくなる）
SIDE = [(k, d, u) for k in (-1, 1) for d, u in ((3.5, .001), (7., .004), (10.5, .003), (14., .008))]     # 左右, 後ろへ回す角度, 毛先を上げる量
SINK = .0085                                              # 根元のほうを沈めて、横へ流れる髪の下に入れる
# 横髪ともみあげの量：後ろへ流す量, 毛先の高さ（None＝元の長さ）, 太さ, 外への浮き, もとの束の番号。前髪のわきから、もみあげまで、段をつけて長くなる
# 1本 =（耳の前での奥行き z, 毛先の高さ, 幅, 顔からの浮き）。となりと重なる幅にして、すき間を作らない
def locks():
    """（z, 毛先の高さ, 幅, 浮き, 毛先の z）。3本ずつ1つの毛先に集めて、大きな4つの束に見せる。"""
    L = []
    for g, (a, c, tip, zt) in enumerate(((.0560, .0480, 1.484, .0560), (.0445, .0355, 1.456, .0470), (.0320, .0240, 1.428, .0370), (.0205, .0130, 1.408, .0270))):
        for i, k in enumerate((0, .5, 1)): L.append((a + (c - a) * k, tip + (.007, 0, .011)[i] * (1 if g else .6), .0118 + .0008 * g, .0062 + .0006 * i + .0004 * g, zt + (.0008, 0, -.0022)[i]))
    return L + [(.0095, 1.432, .0110, .0098, .0100), (.0050, 1.446, .0100, .0106, .0060)]
def ribbon(z1, tip, wide, lift, zt, top):
    """こめかみの根元から、耳の前へ流れて落ちる、先の細い1本。x は顔の表面＋浮き。"""
    import side
    y = np.concatenate([np.linspace(1.606, 1.47, 22), np.linspace(1.47, tip, 14)[1:]]) if tip < 1.46 else np.linspace(1.606, tip, 30); s = (1.606 - y) / (1.606 - tip); t0 = top(np.clip(y, 1.53, 1.606)); w = S(y, 1.500, 1.578); z = z1 + (t0[:, 1] - z1) * w
    z = z + (zt - z1) * S(s, .50, 1.) * (.4 + .6 * s); f = lambda y, z: side.half(np.maximum(y, 1.455), z); x = f(y, z) + lift - .0022 * w - .10 * np.clip(1.455 - y, 0, .03) - .02 * np.clip(1.425 - y, 0, 1); C = np.stack([x, y, z], 1); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    e = .004; n = np.stack([np.ones_like(y), -(f(y + e, z) - f(y - e, z)) / (2 * e) * (y > 1.46), -(f(y, z + e) - f(y, z - e)) / (2 * e)], 1); n -= (n * T).sum(1)[:, None] * T; n /= np.linalg.norm(n, axis=1, keepdims=True); B = np.cross(T, n); W = wide * (.55 + .45 * S(s, 0, .25)) * np.clip(1 - np.clip((s - .56) / .44, 0, 1) ** 1.7, .004, 1); P, N, U, K = [], [], [], []
    for u in (0, .25, .5, .75, 1): v = 2 * u - 1; P.append(C + B * (W * (u - .5))[:, None] + n * (.0011 * (1 - v * v) * W / wide)[:, None]); q = n + B * v * .45; N.append(q / np.linalg.norm(q, axis=1, keepdims=True)); U.append(np.stack([np.full_like(s, u), .13 + .87 * s], 1)); K.append(np.full(len(s), 214 - 38 * abs(v) ** 2))
    P.append(C - n * .0007); N.append(-n); U.append(np.stack([np.full_like(s, .5), .13 + .87 * s], 1)); K.append(np.full(len(s), 143)); m = len(s); F = []
    for a, c in ((0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 0)):
        for r in range(m - 1): F += [(a * m + r, c * m + r, a * m + r + 1), (c * m + r, c * m + r + 1, a * m + r + 1)]
    P, N, F = np.concatenate(P), np.concatenate(N), np.array(F); h = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); F = np.where(((h * N[F].sum(1)).sum(1) < 0)[:, None], F[:, [0, 2, 1]], F); return P, N, np.concatenate(U), np.concatenate(K), F
def apply(g, b, raw):
    import side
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
    M = next(m for m in g['meshes'] if m['name'] == 'Lengths'); MD = {k: A(v) for k, v in M['primitives'][0]['attributes'].items()}; assert set(MD) == set(D) and M['primitives'][0]['material'] == p['material']; H = {-1: [], 1: []}
    for mm, pp, q, II, R, c, *_ in fringe.parts(g, raw):
        if mm is M and side.lock(mm, q) and len(q) > 200: k = np.flatnonzero(R == c); H[int(np.sign(q[:, 0].mean()))].append((q.astype(float), k, II[R[II[:, 0]] == c].astype(int)))
    rn = g['accessors'][M['primitives'][0]['attributes']['NORMAL']]; rv = g['bufferViews'][rn['bufferView']]; ro = rv.get('byteOffset', 0) + rn.get('byteOffset', 0); RN = np.frombuffer(bytes(raw[ro:ro + rn['count'] * 12]), '<f4').reshape(-1, 3)
    for s in H:
        H[s].sort(key=lambda r: abs(r[0][:, 0].mean())); q0 = np.concatenate([r[0] for r in H[s]]); Lt = line(q0); q, k, f = H[s][-1]
        for arg in locks():
            P, N, U, K, F = ribbon(*arg, Lt); P[:, 0] *= s; N[:, 0] *= s; F = F if s > 0 else F[:, [0, 2, 1]]; e = k[abs(q[:, 1][None] - P[:, 1][:, None]).argmin(1)]; c = MD['COLOR_0'][e].copy(); c[:, 0] = K
            T = {**{a: MD[a][e] for a in MD}, 'POSITION': P.astype('<f4'), 'NORMAL': N.astype('<f4'), 'TEXCOORD_0': U.astype('<f4'), 'COLOR_0': c}; J.append(F + base); [new[a].append(T[a]) for a in D]; base += len(P)
    b = bytearray(b)
    def add(i, X):
        a = g['accessors'][i]; b.extend(b'\0' * (-len(b) % 4)); o = len(b); X = np.ascontiguousarray(X); b.extend(X.tobytes()); v = {k: w for k, w in g['bufferViews'][a['bufferView']].items() if k == 'target'}; g['bufferViews'].append({'buffer': 0, 'byteOffset': o, 'byteLength': X.nbytes, **v}); a.update(bufferView=len(g['bufferViews']) - 1, count=len(X), byteOffset=0)
        if 'min' in a: a['min'], a['max'] = np.atleast_1d(X.min(0)).tolist(), np.atleast_1d(X.max(0)).tolist()
    for k, i in at.items(): add(i, np.concatenate(new[k]))
    add(p['indices'], np.concatenate(J).astype(I.dtype).reshape(-1, 1)); print('前髪を足した', len(J) - 1, '束'); return bytes(b)
