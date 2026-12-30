"""もみあげを耳のすぐ前へ（ユーザー「もみあげはもっと耳の真横にある感じ」・2026-12-30）。
目じりの横（z=60mm）から下りていた束を、こめかみから後ろへ流し、耳のすぐ前（z=14mm前後）で真下へ落とす。
顔の表面からの浮きは元のまま（side_table.json＝顔の横はばの表。python3 side.py --table で作り直す）。胸の前の毛先は動かさない。"""
import json, os, struct, sys, numpy as np
import fringe
from neck import S, turn
HERE = os.path.dirname(os.path.abspath(__file__)); BACK = float(os.environ.get('SIDE_BACK', .044)); OUT = float(os.environ.get('SIDE_OUT', .003))
TOP = [float(v) for v in os.environ.get("SIDE_TOP", "1.492,1.558").split(",")]
YS, ZS = np.arange(1.40, 1.661, .01), np.arange(-.02, .111, .01)
def table():
    d = open(HERE + '/../../out/minase_v8.vrm', 'rb').read(); n = struct.unpack('<I', d[12:16])[0]; g = json.loads(d[20:20 + n]); b = d[28 + n:]
    def A(i, t, c): a = g['accessors'][i]; v = g['bufferViews'][a['bufferView']]; o = v.get('byteOffset', 0) + a.get('byteOffset', 0); return np.frombuffer(b[o:o + a['count'] * c * np.dtype(t).itemsize], t)
    p = next(g['meshes'][m['mesh']] for m in g['nodes'] if m.get('name') == 'Face' and 'mesh' in m)['primitives'][0]; P = A(p['attributes']['POSITION'], '<f4', 3).reshape(-1, 3).astype(float); T = P[A(p['indices'], {5123: '<u2', 5125: '<u4'}[g['accessors'][p['indices']]['componentType']], 1).reshape(-1, 3)]
    H = np.full((len(YS), len(ZS)), np.nan); a, u, v = T[:, 0], T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]; D = u[:, 1] * v[:, 2] - u[:, 2] * v[:, 1]; D = np.where(abs(D) < 1e-14, np.nan, D)
    for i, y in enumerate(YS):
        for j, z in enumerate(ZS):
            r, s = y - a[:, 1], z - a[:, 2]; k = (r * v[:, 2] - s * v[:, 1]) / D; l = (u[:, 1] * s - u[:, 2] * r) / D; ok = (k >= 0) & (l >= 0) & (k + l <= 1); x = (a[:, 0] + k * u[:, 0] + l * v[:, 0])[ok]
            if len(x) and x.max() > .02: H[i, j] = x.max()
    for j in range(len(ZS)):
        q = np.flatnonzero(~np.isnan(H[:, j])); H[:, j] = np.interp(np.arange(len(YS)), q, H[q, j]) if len(q) else 0
    for _ in range(3): H = (np.pad(H, 1, 'edge')[:-2, 1:-1] + 2 * H + np.pad(H, 1, 'edge')[2:, 1:-1]) / 4; H = (np.pad(H, 1, 'edge')[1:-1, :-2] + 2 * H + np.pad(H, 1, 'edge')[1:-1, 2:]) / 4
    json.dump(np.round(H, 5).tolist(), open(HERE + '/side_table.json', 'w'))
def half(y, z):
    H = half.H; i = np.clip((y - YS[0]) / .01, 0, len(YS) - 1.001); j = np.clip((z - ZS[0]) / .01, 0, len(ZS) - 1.001); a, c = i.astype(int), j.astype(int); i, j = i - a, j - c; return (H[a, c] * (1 - i) + H[a + 1, c] * i) * (1 - j) + (H[a, c + 1] * (1 - i) + H[a + 1, c + 1] * i) * j
def move(p, back=None, out=0.):
    back = BACK if back is None else back
    q = np.asarray(p, float).copy(); x, y, z = q.T.copy(); w = (1 - S(y, TOP[0], TOP[1])) * S(y, 1.322, 1.425); q[:, 2] = z - back * w
    q[:, 0] += np.sign(x) * ((half(y, q[:, 2]) - half(y, z)) * S(y, 1.36, 1.44) + (OUT + out) * w * S(y, 1.40, 1.47)); return q
def lock(m, q): return m.get('name') == 'Lengths' and .045 < abs(q[:, 0].mean()) and q[:, 1].min() > 1.28 and q[:, 1].max() > 1.50 and q[:, 2].max() > .045
def apply(g, b):
    half.H = np.array(json.load(open(HERE + '/side_table.json'))); src = bytes(b); b = bytearray(b); n = 0
    for m, p, q, I, R, c, o, T in fringe.parts(g, src):
        if not lock(m, q): continue
        if len(q) < 200:                          # 針金のように見える細い毛は外す
            for j in np.flatnonzero(R[I[:, 0]] == c): e = o + int(j) * 3 * np.dtype(T).itemsize; b[e:e + 3 * np.dtype(T).itemsize] = np.full(3, I[j, 0], T).tobytes()
            continue
        k = np.flatnonzero(R == c); n += 1; a = g['accessors'][p['attributes']['NORMAL']]; v = g['bufferViews'][a['bufferView']]; on = v.get('byteOffset', 0) + a.get('byteOffset', 0); a = g['accessors'][p['attributes']['POSITION']]; v = g['bufferViews'][a['bufferView']]; op = v.get('byteOffset', 0) + a.get('byteOffset', 0)
        N = np.stack([np.frombuffer(src[on + i * 12:on + i * 12 + 12], '<f4') for i in k]); Q = move(q).astype('<f4'); M = turn(move, q.astype(float), N.astype(float)).astype('<f4')
        for i, u, w in zip(k, Q, M): b[op + i * 12:op + i * 12 + 12] = u.tobytes(); b[on + i * 12:on + i * 12 + 12] = w.tobytes()
    print('もみあげを耳の前へ', n, '束'); return bytes(b)
if __name__ == '__main__': table()
