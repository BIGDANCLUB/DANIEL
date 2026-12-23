"""抱っこされる子ども out/child.glb。顔は作らない。見本 art/child3d/spin/。
子の座標：原点＝おしりの下、+Y 上、+Z＝お母さん側。単位 m。形は距離関数から作り、影は頂点に焼く（キララと同じ無光の素材）。"""
import json, struct, sys
import numpy as np
from pathlib import Path
from multiprocessing import Pool
OUT = Path(__file__).parent / 'out' / 'child.glb'
V = lambda *a: np.array(a, float)
F = np.float32
ln = lambda p: np.sqrt((p * p).sum(-1))
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))

def ell(p, c, r):
    r = V(*r); q = p - V(*c); k = ln(q / r); return k * (k - 1) / np.maximum(ln(q / r**2), 1e-6)
def cap(p, a, b, r1, r2=None):
    a, b = V(*a), V(*b); r2 = r1 if r2 is None else r2
    d = b - a; t = np.clip(((p - a) @ d) / (d @ d), 0, 1)
    return ln(p - a - t[..., None] * d) - (r1 + (r2 - r1) * t)
def along(p, a, b):
    a, b = V(*a), V(*b); d = b - a; return ((p - a) @ d) / (d @ d)
def U(*ds, k=.012):
    r = ds[0]
    for d in ds[1:]:
        h = np.clip(.5 + .5 * (d - r) / k, 0, 1); r = d + (r - d) * h - k * h * (1 - h)
    return r
sub = lambda a, b, k=.004: -U(-a, b, k=k)

# ---- 骨組み（抱かれた姿） ----
SH = {s: V(s * .070, .232, .012) for s in (1, -1)}
EL = {1: V(.118, .184, .070), -1: V(-.132, .186, .036)}
WR = {1: V(.074, .246, .098), -1: V(-.104, .254, .066)}
HIP = {s: V(s * .050, .056, .012) for s in (1, -1)}
KN = {s: V(s * .146, .092, .118) for s in (1, -1)}
AN = {s: V(s * .150, -.044, .108) for s in (1, -1)}
HEAD = V(0, .345, .050)

def wrinkle(p, dirs, amp):
    w = 0
    for (x, y, z, f, ph) in dirs: w = w + np.sin((p @ V(x, y, z)) * f + ph + 1.7 * np.sin(p[..., 0] * 37 + p[..., 1] * 23 + ph))
    return amp * w / len(dirs)

def sweater(p):
    body = U(ell(p, (0, .105, .004), (.092, .062, .078)), ell(p, (0, .175, .008), (.084, .080, .070)), ell(p, (0, .232, .014), (.076, .036, .054)), k=.03)
    # すその上のふくらみ、背中とわきのしわ
    y = p[..., 1]
    body = body + wrinkle(p, [(.3, 1, .1, 118, 0), (-.5, 1, .2, 92, 2)], .0030) * ss(.17, .09, y) * ss(.045, .075, y)
    body = body + wrinkle(p, [(1, .7, 0, 96, 1), (-1, .8, 0, 88, 0)], .0021) * ss(.14, .22, y)
    arms = []
    for s in (1, -1):
        a = U(cap(p, SH[s], EL[s], .037, .036), cap(p, EL[s], WR[s], .036, .029), k=.012)
        t = along(p, EL[s], WR[s]); near = np.exp(-(ln(p - EL[s]) / .036)**2)
        a = a + .0032 * np.sin(t * 24 + 2 * np.sin(p[..., 0] * 60)) * ss(.3, .8, t) + .0036 * np.sin((p @ V(s * .5, 1, -.6)) * 150) * near
        arms.append(a)
    d = U(body, *arms, k=.016)
    hem = np.maximum(np.abs(y - .060) - .012, ell(p, (0, .062, .002), (.096, .13, .086)))
    hem = hem + .0006 * np.cos(np.arctan2(p[..., 0], p[..., 2]) * 60)
    neck = ell(p, (0, .262, .020), (.044, .017, .040))
    d = np.maximum(d, .056 - y)
    d = U(d, hem - .003, neck, k=.005)
    for s in (1, -1):
        ax = (WR[s] - EL[s]) / np.linalg.norm(WR[s] - EL[s]); c = WR[s] + ax * .012
        q = p - c; h = q @ ax; r = ln(q - h[..., None] * ax)
        d = U(d, np.maximum(np.abs(h) - .010, r - .0245) - .003, k=.004)
    return d

def hand(s):
    ax = (WR[s] - EL[s]) / np.linalg.norm(WR[s] - EL[s]); c = WR[s] + ax * .036
    side = np.cross(ax, V(0, 0, 1)); side /= np.linalg.norm(side); up = np.cross(side, ax)
    def f(p):
        d = U(ell(p, c, (.0205, .0205, .0195)), cap(p, WR[s], c, .013), k=.008)
        for i in range(4):
            o = c + side * (i - 1.5) * .0092 + ax * .011
            d = U(d, cap(p, o - up * .010, o + up * .010, .0066), k=.0028)
        return U(d, cap(p, c - side * .017 - ax * .004, c - side * .013 + ax * .013, .0068), k=.003)
    return f

def trousers(p):
    d = U(ell(p, (0, .046, .000), (.085, .048, .076)), k=.02)
    for s in (1, -1):
        t = along(p, HIP[s], KN[s])
        leg = cap(p, HIP[s], KN[s], .051, .044) + .0034 * np.sin(t * 17 + 2.2 * np.sin(p[..., 1] * 70)) * ss(.2, .55, t)
        d = U(d, leg, k=.022)
    return d + wrinkle(p, [(1, .4, .8, 110, 0), (-1, .5, .7, 101, 1)], .0014)

def shin(s):
    k, a = KN[s], AN[s]
    def f(p):
        t = along(p, k, a)
        return U(cap(p, k, k + (a - k) * .80, .0445, .038) + .0033 * np.sin(t * 27 + 1.8 * np.sin(p[..., 0] * 80)) * ss(.1, .5, t), k=.01)
    return f
def cuff(s):
    k, a = KN[s], AN[s]; ax = (a - k) / np.linalg.norm(a - k); c = k + (a - k) * .97
    def f(p):
        q = p - c; h = q @ ax; r = ln(q - h[..., None] * ax)
        return np.maximum(np.abs(h) - .009, r - .030) - .003
    return f
TOE = {s: V(s * .30, -.62, .72) / np.linalg.norm(V(s * .30, -.62, .72)) for s in (1, -1)}
def footframe(s):
    z = TOE[s]; y = V(0, 1, 0) - z * z[1]; y /= np.linalg.norm(y); return np.stack([np.cross(y, z), y, z])
def sock(s): return lambda p: cap(p, AN[s] + V(0, .012, 0), AN[s] - V(0, .026, 0), .0235, .0245)
def shoe(s):
    R = footframe(s); o = AN[s] - V(0, .036, 0)
    def f(p):
        q = (p - o) @ R.T
        d = U(ell(q, (0, -.004, .040), (.031, .026, .046)), ell(q, (0, .003, -.004), (.029, .033, .033)), k=.016)
        d = sub(d, cap(q, (0, .030, -.004), (0, .08, -.004), .019), k=.005)
        st = np.maximum(np.abs(q[..., 2] - .026) - .0075, d - .0035)
        st2 = np.maximum(np.abs(q[..., 2] - .046) - .0065, d - .0035)
        return U(np.maximum(d, -.020 - q[..., 1]), np.maximum(st, -.004 - q[..., 1]), np.maximum(st2, -.004 - q[..., 1]), k=.002)
    return f
def sole(s):
    R = footframe(s); o = AN[s] - V(0, .036, 0)
    def f(p):
        q = (p - o) @ R.T; e = q.copy(); e[..., 1] = 0
        d = U(ell(e, (0, 0, .040), (.0335, .05, .049)), ell(e, (0, 0, -.004), (.0315, .05, .0355)), k=.02)
        return np.maximum(d, np.abs(q[..., 1] + .023) - .0052) - .0015
    return f

def skull(p): return U(ell(p, HEAD, (.080, .086, .083)), ell(p, HEAD + V(0, -.034, .020), (.062, .046, .055)), cap(p, (0, .245, .022), HEAD - V(0, .04, 0), .031), k=.02)
def hair(p):
    q = p - HEAD; a = np.arctan2(q[..., 0], -q[..., 2]); y = q[..., 1]
    lock = .0034 * np.abs(np.sin(a * 9 + 1.3 * np.sin(y * 55 + a * 3)))**.6 + .0012 * np.sin(a * 47 + y * 40)
    d = U(ell(p, HEAD + V(0, .004, -.004), (.090, .093, .092)), ell(p, HEAD + V(0, -.040, -.010), (.092, .052, .084)), k=.025) - lock
    edge = -.071 - .010 * np.abs(np.sin(a * 9 + .5)) - .004 * np.sin(a * 23)
    d = np.maximum(d, (edge - y) * .8)
    return np.maximum(d, -(ell(p, HEAD + V(0, -.052, .012), (.071, .055, .070))))

TILT = np.array([[1, 0, 0], [0, np.cos(.10), -np.sin(.10)], [0, np.sin(.10), np.cos(.10)]])
def hatq(p): return (p - HEAD - V(0, .026, -.004)) @ TILT.T
def hat(p):
    q = hatq(p); a = np.arctan2(q[..., 0], q[..., 2]); r = ln(q[..., [0, 2]]); y = q[..., 1]
    seam = .0016 * np.exp(-((np.abs(((a / (np.pi / 3)) + .5) % 1 - .5) * r) / .0025)**2)
    dome = np.abs(ell(q, (0, .000, 0), (.0985, .083, .1005)) + seam + .0008 * np.sin(a * 5 + y * 60)) - .0022
    dome = np.maximum(dome, -y - .002)
    # つば：外へ下がる。ゆるい波
    u = np.clip((r - .096) / .042, -.4, 1.4)
    yy = -.004 - .030 * u - .008 * u * u + .0035 * np.sin(a * 3 + .6) * np.clip(u, 0, 1)
    brim = -U(-(np.abs(y - yy) * .80 - .0030), -np.maximum(r - .139, .0935 - r), k=.004)
    band = np.maximum(np.abs(y - .004) - .007, np.abs(r - .0995) - .0018)
    return U(dome, brim, band, ell(q, (0, .083, 0), (.010, .006, .010)), k=.004)

# ---- 格子 → 面（surface nets） ----
def nets(f, lo, hi, h):
    ax = [np.arange(a, b + h, h) for a, b in zip(lo, hi)]
    g = np.stack(np.meshgrid(*ax, indexing='ij'), -1); n = g.shape[:3]
    d = np.concatenate([f(s.astype(float)).astype(F) for s in np.array_split(g, max(1, n[0] // 12))])
    neg = d < 0; c = np.zeros([k - 1 for k in n], int)
    for i in (0, 1):
        for j in (0, 1):
            for k in (0, 1): c += neg[i:n[0]-1+i, j:n[1]-1+j, k:n[2]-1+k]
    act = (c > 0) & (c < 8); idx = np.full(act.shape, -1); idx[act] = np.arange(act.sum()); I = np.argwhere(act)
    P = np.zeros((len(I), 3)); W = np.zeros(len(I))
    E = [(a, b, ax_) for ax_ in range(3) for a in (0, 1) for b in (0, 1)]
    for a, b, k in E:
        o = [0, 0, 0]; r = [m for m in range(3) if m != k]; o[r[0]], o[r[1]] = a, b
        A = I + o; B = A.copy(); B[:, k] += 1
        da, db = d[tuple(A.T)], d[tuple(B.T)]; m = (da < 0) != (db < 0); t = np.where(m, da / np.where(m, da - db, 1), 0)
        q = A.astype(float); q[:, k] += t; P[m] += q[m]; W[m] += 1
    P = P / W[:, None] * h + V(*[a[0] for a in ax]); T = []
    for k in range(3):
        r = [m for m in range(3) if m != k]
        A = neg; s0 = [slice(1, -1)] * 3; s0[k] = slice(0, -1); s1 = list(s0); s1[k] = slice(1, None)
        m = A[tuple(s0)] != A[tuple(s1)]; J = np.argwhere(m); off = np.ones(3, int); off[k] = 0; J = J + off
        ins = A[tuple(J.T)]; e0 = np.zeros(3, int); e0[r[0]] = 1; e1 = np.zeros(3, int); e1[r[1]] = 1
        q = [idx[tuple((J - x).T)] for x in (e0 + e1, e1, 0 * e0, e0)]
        q = np.stack(q, 1); flip = ins if k != 1 else ~ins
        q = np.where(flip[:, None], q, q[:, ::-1]); T += [q[:, [0, 1, 2]], q[:, [0, 2, 3]]]
    T = np.concatenate(T); T = T[(T >= 0).all(1)]
    def grad(p, e=.0007): return np.stack([f(p + V(*(np.eye(3)[i] * e))) - f(p - V(*(np.eye(3)[i] * e))) for i in range(3)], -1)
    for _ in range(2):
        N = grad(P); L = ln(N)[:, None] + 1e-9; P = P - np.clip(f(P)[:, None] / np.maximum(L / .0014, .5), -h, h) * N / L
    N = grad(P); N /= ln(N)[:, None] + 1e-9
    a, b, c = P[T[:, 0]], P[T[:, 1]], P[T[:, 2]]
    if (np.cross(b - a, c - a) * N[T[:, 0]]).sum() < 0: T = T[:, ::-1]
    return P, N, T

srgb = lambda h: np.array([int(h[i:i+2], 16) for i in (0, 2, 4)]) / 255
lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055)**2.4)
def star(q, r):  # 五角の星（正面の座標）
    a = np.arctan2(q[:, 0], q[:, 1]); k = 2 * np.pi / 5; a = np.abs((a + k / 2) % k - k / 2); R = ln(q)
    x, y = R * np.sin(a), R * np.cos(a); return x * np.cos(.95) + y * np.sin(.95) - r * np.sin(.95) if False else (y * .588 + x * .809) - r * .588
CREAM, GREEN, SAGE, DARK = 'fbf1df', 'bfd6b8', 'b3c29a', '5b3a30'
SHADE = dict(cream='dcb9a8', green='8fb09c', sage='84997a', hat='d38f28', hair='3a221f', skin='f0ab92', white='cdb9b6', sole='b97a3c')

def everything(p):
    d = [sweater(p), trousers(p), skull(p), hat(p)] + [g(s)(p) for s in (1, -1) for g in (shin, shoe)]
    return np.min(d, 0)
def paint(name, P, N):
    s = -1 if name.endswith('R') else 1; key = name[:-1] if name[-1] in 'LR' and name != 'Hair' else name
    n = len(P); base = np.tile(srgb(CREAM), (n, 1)); sh = np.tile(srgb(SHADE['cream']), (n, 1)); line = np.zeros(n)
    def put(m, c, d): base[m] = srgb(c); sh[m] = srgb(d)
    if key == 'Sweater':
        cu = np.zeros(n, bool)
        for k in (1, -1): cu |= (along(P, EL[k], WR[k]) > 1.02) & (ln(P - WR[k]) < .042)
        ne = ell(P, (0, .262, .020), (.047, .020, .043)) < .001
        put((P[:, 1] < .0745) | cu | ne, GREEN, SHADE['green'])
        rib = np.cos(np.arctan2(P[:, 0], P[:, 2]) * 60); line = np.where(P[:, 1] < .0745, .13 * ss(.3, .9, rib), 0)
        q = np.stack([P[:, 0] - .0, P[:, 1] - .170], 1); d = star(q, .031); back = N[:, 2] < -.2
        w = (back * ss(.0011, -.0011, d))[:, None] if False else (back * (1 - ss(-.0010, .0010, d)))[:, None]; base = base + (srgb('f6b13c') - base) * w; sh = sh + (srgb('d98a2a') - sh) * w; line = np.maximum(line, .6 * back * np.exp(-((d - .0008) / .0011)**2))
    elif key == 'Trousers': put(np.ones(n, bool), SAGE, SHADE['sage'])
    elif key == 'Shin': put(np.ones(n, bool), SAGE, SHADE['sage'])
    elif key == 'Cuff': put(np.ones(n, bool), '9fb189', '70866a')
    elif key == 'Sock': put(np.ones(n, bool), 'fffaf0', SHADE['white'])
    elif key == 'Shoe':
        q = (P - AN[s] + V(0, .036, 0)) @ footframe(s).T; put(np.ones(n, bool), 'fffaf0', SHADE['white'])
        st = (np.abs(q[:, 2] - .026) < .0078) | (np.abs(q[:, 2] - .046) < .0068); put(st & (q[:, 1] > -.004), 'a9cbb4', '789d8b')
        # かかとの小さなクマ
        he = q[:, 2] < -.018; x, y = q[:, 0], q[:, 1] + .001
        bear = np.minimum.reduce([np.hypot(x, y) - .0105, np.hypot(np.abs(x) - .008, y - .009) - .0042]); put(he & (bear < 0), 'c98a4e', '9c6236')
        put(he & (np.hypot(x, y + .003) < .0045), 'f6dcb8', 'd3aa84'); line = .8 * (he & (np.hypot(np.abs(x) - .0042, y - .0022) < .0013))
    elif key == 'Sole': put(np.ones(n, bool), 'e2a45c', SHADE['sole'])
    elif key in ('Head', 'Hand'):
        put(np.ones(n, bool), 'ffdcc6', SHADE['skin'])
    elif key == 'Hair':
        put(np.ones(n, bool), '6b4336', SHADE['hair']); q = P - HEAD; a = np.arctan2(q[:, 0], -q[:, 2])
        g = np.exp(-((q[:, 1] + .030 + .006 * np.sin(a * 9)) / .010)**2) * (np.sin(a * 21) > -.2); base = base + g[:, None] * .16
        line = .35 * (np.sin(a * 47 + q[:, 1] * 40) < -.86)
    elif key == 'Hat':
        put(np.ones(n, bool), 'ffd04a', SHADE['hat']); q = hatq(P); a = np.arctan2(q[:, 0], q[:, 2]); r = ln(q[:, [0, 2]])
        g = np.abs(((a / (np.pi / 3)) + .5) % 1 - .5) * np.pi / 3 * r; line = .55 * ((g < .0011) & (q[:, 1] > .004))
        for R in (.109, .121, .132): line = np.maximum(line, .28 * ((np.abs(r - R) < .0009) & (np.sin(a * 110) > -.3)))
        put((np.abs(q[:, 1] - .004) < .0075) & (np.abs(r - .100) < .004) & (N[:, 1] < .5), 'f0b536', 'b97a22')
        put((N[:, 1] < -.35) & (r < .139), 'e9b95a', 'ad7a35')
    L = V(-.25, .86, -.45); L /= np.linalg.norm(L)
    lam = N @ L; ao = 1.
    for h in (.006, .014, .028): ao = ao - .30 * np.clip(1 - everything(P + N * h) / h, 0, 1.2)
    ao = np.clip(ao, 0, 1); lit = lam * .5 + .5; v = ss(.40, .60, lit * (.55 + .45 * ao)); v = .82 * v + .18 * ss(.2, .95, lit * ao)
    c = sh + (base - sh) * v[:, None]; c = c * (1 - .16 * (1 - ao))[:, None]
    c = c + (srgb(DARK) - c) * line[:, None]
    return lin(np.clip(c, 0, 1))

PIV = dict(Head=V(0, .262, .022), Hair=V(0, .262, .022), Hat=V(0, .262, .022))
def build(a):
    name, f, lo, hi, h = a; f = eval(f); P, N, T = nets(f, lo, hi, h); return name, P, N, T, paint(name, P, N)
if __name__ == '__main__':
    J = [('Sweater', 'sweater', (-.20, .03, -.09), (.20, .31, .17), .0017), ('Trousers', 'trousers', (-.21, -.02, -.10), (.21, .15, .18), .0023),
         ('Head', 'skull', (-.1, .20, -.06), (.1, .45, .15), .0030), ('Hair', 'hair', (-.11, .24, -.07), (.11, .46, .16), .0022), ('Hat', 'hat', (-.16, .30, -.12), (.16, .49, .21), .0016)]
    for s, t in ((1, 'L'), (-1, 'R')):
        def b(c, r): return tuple(V(*c) - r), tuple(V(*c) + r)
        J += [('Hand' + t, f'hand({s})', *b(WR[s] + V(0, .02, .02), .045), .0013), ('Shin' + t, f'shin({s})', *b((KN[s] + AN[s]) / 2 + V(0, .01, 0), .125), .0023), ('Cuff' + t, f'cuff({s})', *b(AN[s], .045), .0016),
              ('Sock' + t, f'sock({s})', *b(AN[s], .055), .0018), ('Shoe' + t, f'shoe({s})', *b(AN[s] - V(0, .05, -.02), .085), .0012), ('Sole' + t, f'sole({s})', *b(AN[s] - V(0, .05, -.02), .09), .0014)]
        for k in ('Shin', 'Cuff', 'Sock', 'Shoe', 'Sole'): PIV[k + t] = KN[s]
        PIV['Hand' + t] = WR[s]
    with Pool(4) as pool: R = pool.map(build, J, chunksize=1)
    B = bytearray(); D = dict(asset=dict(version='2.0', generator='DM-008 child.py'), extensionsUsed=['KHR_materials_unlit'], scene=0, scenes=[dict(nodes=[0])], nodes=[dict(name='Child', children=[])], meshes=[], accessors=[], bufferViews=[],
        materials=[dict(name='Child painted', pbrMetallicRoughness=dict(metallicFactor=0, roughnessFactor=1), extensions=dict(KHR_materials_unlit={}))])
    def acc(a, typ, ct, tgt, mm=False, norm=False):
        B.extend(b'\0' * (-len(B) % 4)); D['bufferViews'].append(dict(buffer=0, byteOffset=len(B), byteLength=a.nbytes, target=tgt)); B.extend(a.tobytes())
        x = dict(bufferView=len(D['bufferViews']) - 1, componentType=ct, count=len(a.reshape(-1) if typ == 'SCALAR' else a), type=typ)
        if mm: x.update(min=a.min(0).tolist(), max=a.max(0).tolist())
        if norm: x['normalized'] = True
        D['accessors'].append(x); return len(D['accessors']) - 1
    joints = {}
    def joint(k, p):
        if k not in joints: D['nodes'].append(dict(name=k, translation=[float(x) for x in p], children=[])); joints[k] = len(D['nodes']) - 1; D['nodes'][0]['children'].append(joints[k])
        return joints[k]
    for name, P, N, T, C in R:
        o = PIV.get(name, V(0, 0, 0)); g = 'HeadJoint' if name in ('Head', 'Hair', 'Hat') else name + 'Joint' if name.startswith('Hand') else 'Knee' + name[-1] if name in PIV else 'Torso'
        C4 = np.concatenate([C, np.ones((len(C), 1))], 1)
        m = dict(attributes=dict(POSITION=acc((P - o).astype('<f4'), 'VEC3', 5126, 34962, True), NORMAL=acc(N.astype('<f4'), 'VEC3', 5126, 34962), COLOR_0=acc(np.round(C4 * 65535).astype('<u2'), 'VEC4', 5123, 34962, norm=True)), indices=acc(T.astype('<u4').reshape(-1), 'SCALAR', 5125, 34963), material=0)
        D['meshes'].append(dict(name=name, primitives=[m])); jt = joint(g, o); D['nodes'].append(dict(name=name, mesh=len(D['meshes']) - 1)); D['nodes'][jt]['children'].append(len(D['nodes']) - 1); print(name, len(P), len(T))
    B.extend(b'\0' * (-len(B) % 4)); D['buffers'] = [dict(byteLength=len(B))]; j = json.dumps(D, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4)
    OUT.write_bytes(struct.pack('<4sIIII', b'glTF', 2, 28 + len(j) + len(B), len(j), 0x4E4F534A) + j + struct.pack('<II', len(B), 0x004E4942) + B); print(OUT.stat().st_size / 1e6, 'MB')
