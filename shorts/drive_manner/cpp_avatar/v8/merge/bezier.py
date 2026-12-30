"""前髪を、毛束1本ずつのベジェ曲線で描き直す（ユーザーの参考動画「ベジェ曲線で髪を作る手順」・2026-12-31。試し版）。
①中心線＝3次ベジェ曲線（4つの点。横の位置 x と高さ y。奥行きは、今の前髪の表面からとる） ②断面＝表がゆるい山・裏が平らの三日月 ③幅も厚みも毛先で 0（1点にすぼむ）。
1本ずつ、点の数字を変えれば、その束だけが動く。"""
import json, struct, numpy as np
import fringe
Z0 = .0; ROOT = 1.624
# (根元 x, 制御点1 x, 制御点2 x, 毛先 x, 毛先 y, 幅 mm, 表面からの浮き mm)
LOCKS = [
 # まん中：眉間へ落ちる大きな束。3本が重なって1つに見え、毛先だけ高さがちがう
 (.004, .000, -.0035, .0010, 1.5030, 21, 1.7), (-.003, -.009, -.0135, -.0085, 1.5110, 19, .9), (.010, .010, .0095, .0135, 1.5120, 19, 1.0), (.014, .018, .0170, .0225, 1.5290, 11, .2), (-.008, -.016, -.0195, -.0195, 1.5270, 12, .2),
 # 左（画面の左）：まゆの上の三角のすき間をはさんで、外へ流れる大きな束
 (-.010, -.032, -.0400, -.0455, 1.5200, 23, .5), (-.015, -.037, -.0470, -.0560, 1.5075, 22, 1.5), (-.021, -.045, -.0560, -.0625, 1.5085, 20, .7), (-.027, -.051, -.0620, -.0710, 1.4965, 22, 1.7), (-.036, -.060, -.0710, -.0770, 1.4950, 20, .8), (-.045, -.067, -.0770, -.0815, 1.4840, 19, 1.4),
 # 右
 (.0165, .0330, .0420, .0480, 1.5185, 23, .6), (.024, .041, .0500, .0585, 1.5060, 22, 1.6), (.030, .048, .0580, .0650, 1.5065, 20, .7), (.036, .055, .0650, .0730, 1.4955, 22, 1.6), (.043, .063, .0730, .0780, 1.4935, 19, .8), (.050, .069, .0780, .0820, 1.4830, 18, 1.4),
 # うしろの短い束：根元のほうのすき間をうめる（毛先はまゆより上）
 (-.004, -.0165, -.0240, -.0280, 1.5530, 19, -.2), (.012, .0200, .0245, .0275, 1.5500, 19, -.1)]
EVEN = LOCKS      # まん中から左右に分かれる形（前の版）
# 大きく流す形（使わない。ユーザー「こんなにガッツリ左に流さなくて良い」・2026-12-31）：分け目は画面の右寄り（x=+20mm）。そこから大きな弧で画面の左へ流れ、左へ行くほど長い。分け目の右は、短く右へ
SWEPT = [
 (.0275, .0305, .0215, .0030, 1.5310, 20, 2.0), (.0225, .0220, .0095, -.0080, 1.5260, 20, 1.4), (.0180, .0135, .0000, -.0180, 1.5235, 20, .9), (.0145, .0060, -.0110, -.0280, 1.5205, 22, 1.6), (.0095, -.0040, -.0220, -.0395, 1.5130, 22, .8), (.0035, -.0140, -.0330, -.0505, 1.5065, 22, 1.6), (-.0045, -.0250, -.0440, -.0605, 1.5000, 22, .9), (-.0135, -.0360, -.0550, -.0695, 1.4950, 21, 1.6), (-.0240, -.0475, -.0655, -.0765, 1.4900, 20, .8), (-.0360, -.0590, -.0740, -.0815, 1.4840, 19, 1.3),
 (.0245, .0310, .0345, .0410, 1.5290, 17, .9), (.0245, .0345, .0425, .0500, 1.5195, 18, .5), (.0265, .0420, .0520, .0590, 1.5085, 20, 1.4), (.0330, .0505, .0610, .0675, 1.5030, 20, .7), (.0400, .0585, .0695, .0750, 1.4960, 19, 1.3), (.0490, .0675, .0775, .0815, 1.4840, 18, 1.2),
 (.0150, .0100, .0000, -.0090, 1.5470, 19, -.1), (.0020, -.0120, -.0260, -.0380, 1.5360, 21, -.4), (.0235, .0310, .0370, .0410, 1.5480, 15, -.2)]
# 今の形（ユーザー「前髪の真ん中部が左右に分かれているのを、少しだけ左に流す程度」・2026-12-31）：左右の束は EVEN のまま。まん中の束だけ、毛先を同じ向き（画面の左）へそろえて少し流す
def lean(L):
    x0, x1, x2, x3, tip, w, up = L; k = max(0., 1 - abs(x3) / .034) if tip < 1.535 else .5 * max(0., 1 - abs(x3 - .005) / .045); return (x0 + .0010 * k, x1 - .0010 * k, x2 - .0050 * k, x3 - .0115 * k, tip, w, up)
LOCKS = [lean(L) for L in EVEN]
# 細い毛（おくれ毛）：(根元 x, 制御点1, 制御点2, 毛先 x, 毛先 y, 幅 mm, 浮き mm)。まゆの上のすき間に落ちる
STRAY = [(-.007, -.022, -.0280, -.0275, 1.5180, 1.5, 1.2), (-.008, -.024, -.0310, -.0320, 1.5285, 1.1, .8), (.014, .0235, .0270, .0195, 1.5150, 1.5, 1.2), (.015, .0260, .0315, .0285, 1.5270, 1.1, .8), (-.001, -.005, -.0110, -.0180, 1.4995, 1.0, 2.2), (.006, .007, .0025, -.0040, 1.5000, 1.0, 2.2),
 (-.018, -.041, -.0515, -.0525, 1.5010, 1.2, 2.0), (.027, .044, .0540, .0545, 1.5000, 1.2, 2.0), (-.030, -.055, -.0665, -.0680, 1.4920, 1.2, 2.0), (.039, .058, .0690, .0700, 1.4910, 1.2, 2.0)]
FINE = 6.2        # 細い束の幅 mm（1本の大きな束を、この幅ぐらいに分ける）
def split(L, k):
    """大きな束を、下じきの束と、毛先の高さ・曲がり方が少しずつちがう細い束に分ける（ユーザー「細かい毛の描きわけも、先ほど添付のが良い」・2026-12-31）"""
    x0, x1, x2, x3, tip, w, up = L; g = np.random.default_rng(700 + k); n = max(2, round(w / FINE)); out = [(x0, x1, x2, x3, tip + .0095, w * .84, up - .55)]; side = 1 if x3 > .018 else -1
    for i in range(n):
        u = (i + .5) / n - .5; e = w * 1e-3 * u; c = 1 - 2 * abs(u); a, b, d = g.uniform(-1, 1, 3)
        out.append((x0 + e * .95, x1 + e * 1.0, x2 + e * (.92 + .10 * a) - side * .0026, x3 + e * (.60 + .20 * b) + side * (.0030 + .0034 * abs(d)), tip + .0088 * (1 - c) * (.35 + .65 * abs(a)) + .0016 * b, w / n * g.uniform(1.22, 1.62), up + .28 * c + .16 * d + .05 * (i % 2)))
    return out
M, K = 30, 7      # 長さ方向の点、断面の点
S = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def cubic(p, t): a, b, c, d = p; u = 1 - t; return u ** 3 * a + 3 * u * u * t * b + 3 * u * t * t * c + t ** 3 * d
def surface(P):
    """今の前髪のいちばん外の表面：頭のまわりの角度と高さ → 中心からの距離"""
    A = np.radians(np.arange(-84, 85, 4.)); Y = np.arange(1.480, 1.6321, .004); th = np.arctan2(P[:, 0], P[:, 2] - Z0); r = np.hypot(P[:, 0], P[:, 2] - Z0); H = np.full((len(Y), len(A)), np.nan)
    for i, y in enumerate(Y):
        k = abs(P[:, 1] - y) < .006
        for j, a in enumerate(A):
            q = r[k & (abs(th - a) < np.radians(5))]
            if len(q) > 3: H[i, j] = np.percentile(q, 80)
    for i in range(len(Y)):
        q = np.flatnonzero(~np.isnan(H[i]))
        if len(q) > 3: H[i] = np.interp(np.arange(len(A)), q, H[i, q])
    for j in range(len(A)): q = np.flatnonzero(~np.isnan(H[:, j])); H[:, j] = np.interp(np.arange(len(Y)), q, H[q, j])
    for _ in range(14): E = np.pad(H, 1, 'edge'); H = (E[:-2, 1:-1] + E[2:, 1:-1] + E[1:-1, :-2] + E[1:-1, 2:] + 4 * H) / 8
    def R(a, y): i = np.clip((y - Y[0]) / .004, 0, len(Y) - 1.001); j = np.clip((a - A[0]) / (A[1] - A[0]), 0, len(A) - 1.001); p, q = i.astype(int), j.astype(int); i, j = i - p, j - q; return (H[p, q] * (1 - i) + H[p + 1, q] * i) * (1 - j) + (H[p, q + 1] * (1 - i) + H[p + 1, q + 1] * i) * j
    return R
def lock(R, x0, x1, x2, x3, tip, wide, lift, leaf=1.75):
    t = np.linspace(0, 1, M); y = cubic((ROOT, ROOT - (ROOT - tip) * .30, tip + (ROOT - tip) * .34, tip), t); x = cubic((x0, x1, x2, x3), t); lift = lift * 1e-3
    def at(x, y, up):                       # 横 x・高さ y の、表面の点（角度は、表面の距離から求める）
        a = np.arctan2(x, .085)
        for _ in range(8): a = np.arcsin(np.clip(x / R(a, y), -.985, .985))
        r = R(a, y) + up; return np.stack([r * np.sin(a), y, Z0 + r * np.cos(a)], -1)
    C = at(x, y, lift * S(t, .05, .35) - .0006 - (.0045 + .055 * max(0., abs(x0) - .015)) * (1 - S(t, 0, .16 + 4. * max(0., abs(x0) - .015)))); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); n = at(x, y, .004) - at(x, y, 0.); n[:, 1] += .0; n -= (n * T).sum(1)[:, None] * T; n /= np.linalg.norm(n, axis=1, keepdims=True); B = np.cross(T, n)
    W = wide * 1e-3 * (.80 + .20 * S(t, 0, .25)) * np.clip(1 - np.clip((t - .42) / .58, 0, 1) ** leaf, 0, 1); D = min(.0021, .00026 * wide) * W / (wide * 1e-3)      # 幅と厚み。毛先は 0
    P, N, U = [], [], []
    for u in np.linspace(0, 1, K): v = 2 * u - 1; P.append(C + B * (W * (u - .5))[:, None] + n * (D * (1 - v * v) - .14 * W * W / .080 * v * v)[:, None]); q = n + B * v * .55; N.append(q / np.linalg.norm(q, axis=1, keepdims=True)); U.append(np.stack([np.full(M, u), .10 + .90 * t], 1))
    P.append(C - n * (.25 * D)[:, None]); N.append(-n); U.append(np.stack([np.full(M, .5), .10 + .90 * t], 1)); F = []; ring = list(range(K + 1))
    for a, c in zip(ring, ring[1:] + ring[:1]):
        for r in range(M - 1): F += [(a * M + r, c * M + r, a * M + r + 1), (c * M + r, c * M + r + 1, a * M + r + 1)]
    P, N, F = np.concatenate(P), np.concatenate(N), np.array(F); h = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); ok = np.linalg.norm(h, axis=1) > 1e-13; F, h = F[ok], h[ok]; F = np.where(((h * N[F].sum(1)).sum(1) < 0)[:, None], F[:, [0, 2, 1]], F); return P, N, np.concatenate(U), F
def apply(g, b):
    m = next(m for m in g['meshes'] if m['name'] == 'Fringe'); p = m['primitives'][0]; at = p['attributes']; C = {5126: '<f4', 5123: '<u2', 5121: 'u1', 5125: '<u4'}; W = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}
    def A(i): a = g['accessors'][i]; v = g['bufferViews'][a['bufferView']]; o = v.get('byteOffset', 0) + a.get('byteOffset', 0); c = W[a['type']]; return np.frombuffer(bytes(b[o:o + a['count'] * c * np.dtype(C[a['componentType']]).itemsize]), C[a['componentType']]).reshape(-1, c)
    D = {k: A(v) for k, v in at.items()}; I = A(p['indices']).reshape(-1, 3); cut = np.zeros(len(I), bool); old = []; n0 = 0
    for mm, pp, q, II, R, c, *_ in fringe.parts({**g, 'meshes': [m]}, bytes(b)):
        t = q[q[:, 1].argmin()]
        if t[1] > 1.4945 and t[2] > .045: j = R[II[:, 0]] == c; cut |= j; old.append(np.flatnonzero(R == c)); n0 += int(((II[j][:, 0] != II[j][:, 1])).sum())
    old = np.concatenate(old); Q = D['POSITION'][old].astype(float); Rf = surface(Q); new = {k: [D[k]] for k in D}; J = [I[~cut]]; base = len(D['POSITION']); n1 = 0
    ALL = [q for k, L in enumerate(LOCKS) for q in (split(L, k) if L[4] < 1.535 else [L])] + STRAY
    for L in ALL:
        P, N, U, F = lock(Rf, *L, leaf=3.1 if 3 < L[5] < 13 else 1.75); e = old[(((Q[None] - P[:, None]) * [1, .6, 1]) ** 2).sum(-1).argmin(1)]; c = D['COLOR_0'][e].copy()
        T = {**{a: D[a][e] for a in D}, 'POSITION': P.astype('<f4'), 'NORMAL': N.astype('<f4'), 'TEXCOORD_0': U.astype('<f4'), 'COLOR_0': c}; J.append(F + base); [new[a].append(T[a]) for a in D]; base += len(P); n1 += len(F)
    b = bytearray(b)
    def add(i, X):
        a = g['accessors'][i]; b.extend(b'\0' * (-len(b) % 4)); o = len(b); X = np.ascontiguousarray(X); b.extend(X.tobytes()); v = {k: w for k, w in g['bufferViews'][a['bufferView']].items() if k == 'target'}; g['bufferViews'].append({'buffer': 0, 'byteOffset': o, 'byteLength': X.nbytes, **v}); a['bufferView'] = len(g['bufferViews']) - 1; a['byteOffset'] = 0; a['count'] = len(X)
        if 'min' in a: a['min'], a['max'] = np.atleast_1d(X.min(0)).tolist(), np.atleast_1d(X.max(0)).tolist()
    for k, i in at.items(): add(i, np.concatenate(new[k]))
    add(p['indices'], np.concatenate(J).astype(I.dtype).reshape(-1, 1)); print('前髪をベジェ曲線に', len(ALL), '本。三角形', n0, '→', n1); return bytes(b)
