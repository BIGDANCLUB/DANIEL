"""顔をやわらかく（ユーザー「なんか今男性の顔に近づいてきてる　なぜ？　分析して修正」・2026-12-30）。
元の動画の正面と測りくらべた差をうめる：目を縦に大きく・瞳を縦長に・まゆを上へ・ほおをふっくら・あごを短く丸く・目と目の間は寄せすぎない・あごの下の線は軽く。
頭の全部の点と、表情のモーフ（動く量）に、場所だけで決まる同じ関数をかける。まばたきも、そのまま閉じる。数字は下の表だけ変えればよい。"""
import numpy as np
EYE = dict(x=.0315, y=1.4925, w=0., h=0.)       # 目の中心と、横・縦の大きくする割合
GAP = .0010                                        # 目を内側へ（片側 m）
BROW = .0036                                       # まゆを上へ
CHEEK = .070                                        # 口の高さの顔の幅を広げる割合
CHIN = .0034                                       # あごの先を上げて短く
NOSE, MOUTH = .0062, .0043                         # 鼻と口を上へ（ユーザー「顔のパーツが離れてるから？」。目から鼻・口までが長く、間のびしていた）。使う所：look.mjs の口・鼻の塗りの高さも同じだけ上げてある
JAW = .0045                                        # 耳へ向かう下の線を上げる
S = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def move(p):
    q = np.asarray(p, float).copy(); x, y, z = q.T.copy(); a = np.abs(x); s = np.sign(x); f = S(z, -.010, .025)
    dx = a - EYE['x']; dy = y - EYE['y']; r = np.sqrt((dx / np.where(dx < 0, .0305, .0400)) ** 2 + (dy / np.where(dy < 0, .0240, .0330)) ** 2); w = (1 - S(r, .72, 1.18)) * f
    q[:, 0] += s * dx * EYE['w'] * w; q[:, 1] += dy * EYE['h'] * w
    g = S(a, .0015, .0145) * (1 - S(a, .0600, .0770)) * S(y, 1.4620, 1.4800) * (1 - S(y, 1.5400, 1.5700)) * f; q[:, 0] -= s * GAP * g
    q[:, 1] += BROW * S(y, 1.5170, 1.5260) * (1 - S(y, 1.5450, 1.5750)) * f
    c = (1 - S(y, 1.4500, 1.4860)) * S(a, .0125, .0330) * S(z, -.045, .015); q[:, 0] += x * CHEEK * c
    q[:, 1] += (MOUTH * S(y, 1.4160, 1.4400) + (NOSE - MOUTH) * S(y, 1.4470, 1.4630) - NOSE * S(y, 1.4665, 1.4900)) * (1 - S(a, .0180, .0460)) * f
    k = 1 - S(y, 1.4180, 1.4350); q[:, 1] += CHIN * k * S(z, .020, .055); q[:, 0] += x * .06 * k * S(z, .020, .055) * (1 - S(a, .0125, .0330))
    q[:, 1] += JAW * (1 - S(y, 1.428, 1.482)) * (1 - S(z, .030, .074)) * S(z, -.022, .018); return q
def turn(p, n):
    e = 1e-4; J = np.stack([(move(p + e * np.eye(3)[k]) - move(p - e * np.eye(3)[k])) / (2 * e) for k in range(3)], 2); m = np.einsum('nji,nj->ni', np.linalg.inv(J), n); return m / np.maximum(1e-9, np.linalg.norm(m, axis=1, keepdims=True))
def full(g, b, i):       # sparse でも、全部の点にして返す
    a = g['accessors'][i]; n = a['count']; out = np.zeros((n, 3), '<f4')
    if 'bufferView' in a: v = g['bufferViews'][a['bufferView']]; o = v.get('byteOffset', 0) + a.get('byteOffset', 0); out[:] = np.frombuffer(bytes(b[o:o + n * 12]), '<f4').reshape(-1, 3)
    if 'sparse' in a:
        s = a['sparse']; m = s['count']; vi = g['bufferViews'][s['indices']['bufferView']]; vv = g['bufferViews'][s['values']['bufferView']]; t = {5121: '<u1', 5123: '<u2', 5125: '<u4'}[s['indices']['componentType']]
        oi = vi.get('byteOffset', 0) + s['indices'].get('byteOffset', 0); ov = vv.get('byteOffset', 0) + s['values'].get('byteOffset', 0); I = np.frombuffer(bytes(b[oi:oi + m * np.dtype(t).itemsize]), t); out[I] = np.frombuffer(bytes(b[ov:ov + m * 12]), '<f4').reshape(-1, 3)
    return out
def apply(g, b):
    b = bytearray(b); done = {}
    def put(i, V):
        a = g['accessors'][i]; V = V.astype('<f4')
        if 'sparse' in a:       # 動く点は同じなので、値だけ入れかえる
            s = a['sparse']; m = s['count']; vi = g['bufferViews'][s['indices']['bufferView']]; vv = g['bufferViews'][s['values']['bufferView']]; t = {5121: '<u1', 5123: '<u2', 5125: '<u4'}[s['indices']['componentType']]; oi = vi.get('byteOffset', 0) + s['indices'].get('byteOffset', 0); ov = vv.get('byteOffset', 0) + s['values'].get('byteOffset', 0); I = np.frombuffer(bytes(b[oi:oi + m * np.dtype(t).itemsize]), t); b[ov:ov + m * 12] = V[I].tobytes()
        else: v = g['bufferViews'][a['bufferView']]; assert not v.get('byteStride'); o = v.get('byteOffset', 0) + a.get('byteOffset', 0); b[o:o + V.nbytes] = V.tobytes()
        if 'min' in a: a['min'] = V.min(0).tolist(); a['max'] = V.max(0).tolist()
    SKIP = ('Hair', 'Gem', 'Metal')
    for m in g['meshes']:
        for p in m['primitives']:
            if g['materials'][p['material']]['name'].startswith(SKIP) or m.get('name') == 'Neck': continue
            i, j = p['attributes']['POSITION'], p['attributes'].get('NORMAL'); P = done[i] if i in done else full(g, b, i)
            for t in p.get('targets', []):
                k = t.get('POSITION')
                if k is None or k in done: continue
                done[k] = 1; D = full(g, b, k); put(k, move(P + D) - move(P))
            if i in done: continue
            done[i] = P; put(i, move(P))
            if j is not None and j not in done: done[j] = 1; put(j, turn(P.astype(float), full(g, b, j)))
    return bytes(b)
