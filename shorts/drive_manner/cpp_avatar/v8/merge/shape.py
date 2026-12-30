"""体の線の微調整（ユーザー「バストもう少し大きめ、ウエスト維持、ヒップほんのもう少しだけ大き目で」・2026-12-29）。
body.glb の点を、場所だけで決まるなめらかな関数で動かす（服・ふちどり・肌が同じだけ動くので、すき間や突きぬけが出ない）。法線も合わせて直す。数字は BUST・HIP だけ変えればよい。"""
import numpy as np
BUST = dict(y=1.212, sy=.050, z=.0085, x=.030)      # 前へ 8.5mm・横へ 3%（いちばん高い所で）。1.13m（ウエスト）から下は動かない
HIP = dict(top=1.035, full=.965, low=.80, end=.45, x=.034, back=.045, front=.012)      # 横 3.4%・後ろ 4.5%・前 1.2%。ベルト（1.05m）と裾は動かない
ARM = dict(y=1.317, z=-.016, up=.135, fore=.120)      # 腕を太く（ユーザー「腕も若干細め？」・2026-12-30）。二の腕 13.5%・前腕 12%。肩の付け根と手首・手は動かさない
S = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def move(p):
    p = np.asarray(p, float); x, y, z = p[:, 0], p[:, 1], p[:, 2]; q = p.copy()
    w = np.exp(-((y - BUST['y']) / BUST['sy']) ** 2) * S(y, 1.125, 1.175) * S(1.325, 0, 1) * (1 - S(y, 1.285, 1.325)) * (1 - S(np.abs(x), .100, .135))
    q[:, 2] += BUST['z'] * w * S(z, .015, .095) * (1 - .55 * S(np.abs(x), .035, .105)); q[:, 0] += x * BUST['x'] * w * S(z, -.02, .05)
    h = (1 - S(y, HIP['full'], HIP['top'])) * S(y, HIP['end'], HIP['low']) * (np.abs(x) < .40); zc = .035
    q[:, 0] += x * HIP['x'] * h; d = z - zc; q[:, 2] += d * h * np.where(d < 0, HIP['back'], HIP['front']); return q
def arm(p):
    q = np.asarray(p, float).copy(); x = np.abs(q[:, 0]); k = (ARM['up'] + (ARM['fore'] - ARM['up']) * S(x, .30, .38)) * S(x, .135, .205) * (1 - S(x, .465, .560)) * (q[:, 1] > 1.10)
    q[:, 1] = ARM['y'] + (q[:, 1] - ARM['y']) * (1 + k); q[:, 2] = ARM['z'] + (q[:, 2] - ARM['z']) * (1 + k); return q
def normal(p, n):
    e = 1e-4; J = np.stack([(move(p + e * np.eye(3)[k]) - move(p - e * np.eye(3)[k])) / (2 * e) for k in range(3)], 2); m = np.einsum('nji,nj->ni', np.linalg.inv(J), n); return m / np.maximum(1e-9, np.linalg.norm(m, axis=1, keepdims=True))
def apply(g, b):      # b＝バイナリ部（書きかえた物を返す）
    b = bytearray(b); seen = set()
    def arr(i):
        a = g['accessors'][i]; v = g['bufferViews'][a['bufferView']]; assert a['componentType'] == 5126 and not v.get('byteStride'), i; o = v.get('byteOffset', 0) + a.get('byteOffset', 0); return o, np.frombuffer(bytes(b[o:o + a['count'] * 12]), '<f4').reshape(-1, 3)
    for m in g['meshes']:
        for p in m['primitives']:
            i, j = p['attributes']['POSITION'], p['attributes'].get('NORMAL')
            if i in seen: continue
            seen.add(i); o, P = arr(i); Q = move(P).astype('<f4'); far = np.abs(P[:, 0]) > .16          # 腕（T の姿勢で横に出ている所）は動かさない
            up = P[:, 1] > 1.10; Q[far & up] = P[far & up]
            if g['materials'][p['material']]['name'] == 'Skin': Q = arm(Q).astype('<f4')
            if j is not None: oj, N = arr(j); M = normal(P, N).astype('<f4'); M[far & up] = N[far & up]; b[oj:oj + M.nbytes] = M.tobytes()
            b[o:o + Q.nbytes] = Q.tobytes(); g['accessors'][i]['min'] = Q.min(0).tolist(); g['accessors'][i]['max'] = Q.max(0).tolist()
    return bytes(b)
