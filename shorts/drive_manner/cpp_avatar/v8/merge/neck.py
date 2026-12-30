"""首とあごの線（ユーザー「斜めから見た時に顔と首のバランスが不自然に見える　首が細い？」・2026-12-30）。
首・えり・えりもとの服を、場所だけで決まる同じ関数で太くする（すき間が出ない）。顔は、あごの先を動かさず、耳へ向かう下の線だけを少し上げる。"""
import numpy as np
NECK = dict(x=.155, front=.0125, back=.0015)      # 横 15.5%・のどを前へ 12.5mm・うなじを後ろへ 1.5mm
JAW = .0055                                        # あごの下の線を、耳の下でいちばん 5.5mm 上げる
S = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def neck(p):
    q = np.asarray(p, float).copy(); x, y, z = q.T.copy(); a = np.abs(x); w = S(y, 1.318, 1.362) * (1 - S(a, .050, .092)); q[:, 0] += x * NECK['x'] * w; q[:, 2] += w * (NECK['front'] * S(z, -.030, .018) - NECK['back'] * (1 - S(z, -.050, -.020))); return q
def jaw(p):
    q = np.asarray(p, float).copy(); x, y, z = q.T; q[:, 1] += JAW * (1 - S(y, 1.428, 1.482)) * (1 - S(z, .030, .074)) * S(z, -.022, .018); return q
def turn(f, p, n):
    e = 1e-4; J = np.stack([(f(p + e * np.eye(3)[k]) - f(p - e * np.eye(3)[k])) / (2 * e) for k in range(3)], 2); m = np.einsum('nji,nj->ni', np.linalg.inv(J), n); return m / np.maximum(1e-9, np.linalg.norm(m, axis=1, keepdims=True))
def apply(g, b):
    b = bytearray(b); seen = set()
    def arr(i):
        a = g['accessors'][i]; v = g['bufferViews'][a['bufferView']]; assert a['componentType'] == 5126 and not v.get('byteStride'), i; o = v.get('byteOffset', 0) + a.get('byteOffset', 0); return o, np.frombuffer(bytes(b[o:o + a['count'] * 12]), '<f4').reshape(-1, 3)
    for m in g['meshes']:
        nm = m.get('name', ''); f = jaw if nm == 'Face' else neck if nm == 'Neck' or any(k in nm for k in ('Neck shoulders', 'Neckband', 'Bodice')) else None
        if not f: continue
        for p in m['primitives']:
            i, j = p['attributes']['POSITION'], p['attributes'].get('NORMAL')
            if i in seen: continue
            seen.add(i); o, P = arr(i); Q = f(P).astype('<f4'); b[o:o + Q.nbytes] = Q.tobytes(); g['accessors'][i]['min'] = Q.min(0).tolist(); g['accessors'][i]['max'] = Q.max(0).tolist()
            if j is not None: oj, N = arr(j); M = turn(f, P.astype(float), N).astype('<f4'); b[oj:oj + M.nbytes] = M.tobytes()
    return bytes(b)
