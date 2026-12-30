"""目と目の幅を少しだけせまくする（ユーザー「もう少しだけ目と目の幅を抑える？」・2026-12-30）。
頭の点を、場所だけで決まるなめらかな関数で内側へ動かす。目・まゆ・まつ毛は形を変えずに平行移動し、鼻すじ・ほお・こめかみで0に戻る。数字は G だけ変えればよい（m。片側）。"""
import numpy as np
G = .0020
S = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def move(p):
    q = np.asarray(p, float).copy(); x, y, z = q.T; a = np.abs(x); w = S(a, .0015, .0145) * (1 - S(a, .0600, .0770)) * S(y, 1.4600, 1.4800) * (1 - S(y, 1.5320, 1.5600)) * S(z, -.005, .030); q[:, 0] -= np.sign(x) * G * w; return q
def apply(g, b):
    b = bytearray(b); seen = set(); OK = ('FaceSkin', 'EyeWhite', 'Iris', 'EyeShine', 'Lash', 'Brow', 'LidLine')
    for m in g['meshes']:
        for p in m['primitives']:
            i = p['attributes']['POSITION']
            if i in seen or g['materials'][p['material']]['name'] not in OK: continue
            seen.add(i); a = g['accessors'][i]; v = g['bufferViews'][a['bufferView']]; assert a['componentType'] == 5126 and not v.get('byteStride'); o = v.get('byteOffset', 0) + a.get('byteOffset', 0); P = np.frombuffer(bytes(b[o:o + a['count'] * 12]), '<f4').reshape(-1, 3); Q = move(P).astype('<f4'); b[o:o + Q.nbytes] = Q.tobytes(); a['min'] = Q.min(0).tolist(); a['max'] = Q.max(0).tolist()
    return bytes(b)
