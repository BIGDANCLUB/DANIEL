"""感情が大きく動く場面の背景エフェクト集（横 1920x1080 / 30fps 用の試作）。

どの関数も  fx_xxx(t) -> float32 BGR (1080, 1920, 3)  値は 0..1。t は場面が始まってからの秒数。
絵はすべてこのファイルの中で描く（外部画像なし）。乱数は固定なので同じ t なら同じ絵になる。
"""
import math
from functools import lru_cache

import cv2
import numpy as np

W, H = 1920, 1080
TAU = 2 * math.pi
BROWN = "5a3b34"


# ---------------------------------------------------------------- 共通の道具
def _c(hx):
    """"rrggbb" -> BGR 0..1"""
    return tuple(int(hx[i:i + 2], 16) / 255 for i in (4, 2, 0))


def _c8(hx):
    return tuple(int(hx[i:i + 2], 16) for i in (4, 2, 0))


def _clip01(x):
    return min(max(x, 0.0), 1.0)


def _ease(t, d=0.3):
    p = _clip01(t / d)
    return 1 - (1 - p) ** 3


def _pop(t, d=0.3, over=1.9):
    """0 から始まって少し行き過ぎてから 1 に落ち着く。"""
    p = _clip01(t / d)
    return 0.0 if p <= 0 else 1 + (over + 1) * (p - 1) ** 3 + over * (p - 1) ** 2


def _rnd(*k):
    """整数の組から決まる 0..1 の乱数。"""
    v = 0x9E3779B9
    for a in k:
        v = ((v ^ (int(a) + 0x7F4A7C15)) * 0x5BD1E995) & 0xFFFFFFFF
        v ^= v >> 15
    return v / 0xFFFFFFFF


def _smooth(e0, e1, x):
    p = np.clip((x - e0) / (e1 - e0), 0, 1)
    return p * p * (3 - 2 * p)


@lru_cache(None)
def _grid(div):
    """画面座標（1920x1080 の px）を 1/div の細かさで返す。"""
    x = (np.arange(W // div, dtype=np.float32) + 0.5) * div
    y = (np.arange(H // div, dtype=np.float32) + 0.5) * div
    return np.meshgrid(x, y)


@lru_cache(None)
def _grain():
    """紙のようなごく弱いざらつき。"""
    g = np.random.default_rng(3).normal(0, 1, (H // 2, W // 2)).astype(np.float32)
    g = cv2.resize(cv2.GaussianBlur(g, (0, 0), 0.8), (W, H))
    return cv2.merge([1 + g * 0.02] * 3)


def _up(img):
    return cv2.resize(img.astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR)


def _finish(out):
    cv2.multiply(out, _grain(), out)
    return np.clip(out, 0, 1, out=out)


def _mix(a, b, m):
    """色 a,b（BGR タプルか画像）を m（2 次元）で混ぜる。"""
    m = m[..., None]
    return np.asarray(a, np.float32) * (1 - m) + np.asarray(b, np.float32) * m


def _polys(out, items):
    """[(点の列, 色hex)] をなめらかな縁で塗る。"""
    im = (np.clip(out, 0, 1) * 255).astype(np.uint8)
    for pts, col in items:
        cv2.fillPoly(im, [np.round(np.asarray(pts) * 16).astype(np.int32)], _c8(col), cv2.LINE_AA, 4)
    return im.astype(np.float32) * (1 / 255)


# ---------------------------------------------------------------- シール絵
SS = 3


class Pen:
    """真ん中が (0,0)、1 単位 = 1px の小さな紙。3 倍で描いてから縮める。"""

    def __init__(self, w=320, h=320):
        self.w, self.h = w, h
        self.im = np.zeros((h * SS, w * SS, 4), np.uint8)

    def _p(self, pts):
        p = (np.asarray(pts, np.float64) + (self.w / 2, self.h / 2)) * SS
        return np.round(p * 16).astype(np.int32)

    def poly(self, pts, col):
        cv2.fillPoly(self.im, [self._p(pts)], (*_c8(col), 255), cv2.LINE_AA, 4)

    def ell(self, cx, cy, rx, ry, col, rot=0, a0=0, a1=360):
        self.poly(_ell(cx, cy, rx, ry, rot, a0, a1), col)

    def line(self, pts, col, w):
        for a, b in zip(pts[:-1], pts[1:]):
            q = self._p([a, b])
            cv2.line(self.im, tuple(map(int, q[0])), tuple(map(int, q[1])), (*_c8(col), 255),
                     int(w * SS), cv2.LINE_AA, 4)

    def blob(self, shapes, col, soft=8):
        """複数の形をくっつけて、つなぎ目と角を丸くした形を塗る。"""
        m = np.zeros(self.im.shape[:2], np.uint8)
        for s in shapes:
            cv2.fillPoly(m, [self._p(s)], 255, cv2.LINE_AA, 4)
        m = cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), soft * SS)
        m = _smooth(0.46, 0.54, m)[..., None]
        top = np.array([*_c8(col), 255], np.float32)
        self.im = (self.im * (1 - m) + top * m).astype(np.uint8)
        return m[..., 0]

    def shade(self, col, dx, dy, amt=0.35):
        """右下がわに薄い影（形の内側だけ）。"""
        a = self.im[..., 3].astype(np.float32) / 255
        M = np.float32([[1, 0, dx * SS], [0, 1, dy * SS]])
        in_ = cv2.warpAffine(a, M, a.shape[::-1])
        m = (np.clip(a - in_, 0, 1) * amt)[..., None]
        self.im[..., :3] = (self.im[..., :3] * (1 - m) + np.array(_c8(col), np.float32) * m).astype(np.uint8)

    def done(self, line=BROWN, lw=5, white=9, wcol="ffffff"):
        """縁取り（線 + 白フチ）を付けて、合成しやすい形にする。"""
        a = self.im[..., 3].astype(np.float32) / 255
        rgb = self.im[..., :3].astype(np.float32) / 255 * a[..., None]

        def grow(r):
            k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r * SS + 1,) * 2)
            return cv2.GaussianBlur(cv2.dilate(a, k), (0, 0), 1.2)
        for r, col in ((lw, line), (lw + white, wcol)):
            if col is None or r <= 0:
                continue
            g = np.maximum(grow(r), a)
            rgb = rgb + np.array(_c(col), np.float32) * (g - a)[..., None]
            a = g
        im = np.dstack([rgb, a]).astype(np.float32)
        mips = [cv2.resize(im, (self.w, self.h), interpolation=cv2.INTER_AREA)]
        for _ in range(3):
            q = mips[-1]
            mips.append(cv2.resize(q, (q.shape[1] // 2, q.shape[0] // 2), interpolation=cv2.INTER_AREA))
        return mips


def _ell(cx, cy, rx, ry, rot=0, a0=0, a1=360):
    a = np.radians(np.linspace(a0, a1, 72))
    x, y = np.cos(a) * rx, np.sin(a) * ry
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    return np.stack([cx + x * c - y * s, cy + x * s + y * c], 1)


def _put(out, mips, cx, cy, sc=1.0, rot=0.0, sx=1.0, al=1.0, anchor=(0, 0)):
    """シール絵を (cx,cy) に置く。rot は度、sx は横だけの伸び縮み、anchor は回転の中心（絵の座標）。"""
    if sc <= 0.02 or al <= 0.01:
        return
    lv = 0
    while lv < 3 and sc * 2 ** (lv + 1) <= 1.05:
        lv += 1
    im = mips[lv]
    k = sc * 2 ** lv
    h, w = im.shape[:2]
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    sx = sx if abs(sx) > 0.04 else 0.04
    A = np.array([[c * k * sx, -s * k], [s * k * sx, c * k]])
    f = 2.0 ** -lv
    off = np.array([cx, cy]) - A @ (np.array([w / 2 - 0.5, h / 2 - 0.5]) + np.array(anchor) * f)
    cor = (A @ np.array([[0, w, w, 0], [0, 0, h, h]], float)).T + off
    x0, y0 = np.maximum(np.floor(cor.min(0)).astype(int), 0)
    x1, y1 = np.minimum(np.ceil(cor.max(0)).astype(int) + 1, (W, H))
    if x1 <= x0 or y1 <= y0:
        return
    M = np.hstack([A, (off - (x0, y0))[:, None]])
    q = cv2.warpAffine(im, M, (int(x1 - x0), int(y1 - y0)), flags=cv2.INTER_LINEAR)
    if al < 1:
        q *= al
    d = out[y0:y1, x0:x1]
    d *= 1 - q[..., 3:]
    d += q[..., :3]


def _paw_shapes():
    pad = [_ell(0, 34, 50, 40), _ell(-36, 60, 32, 27, -12), _ell(36, 60, 32, 27, 12), _ell(0, 10, 30, 26)]
    toes = [_ell(-33, -66, 23, 33, -8), _ell(33, -66, 23, 33, 8),
            _ell(-86, -20, 21, 30, -26), _ell(86, -20, 21, 30, 26)]
    return pad, toes


@lru_cache(None)
def s_paw(col, light, line="ffffff"):
    """肉球（大きい球 1 つ + 指 4 つ）。"""
    p = Pen(300, 300)
    pad, toes = _paw_shapes()
    p.blob(pad, col, 7)
    for e in toes:
        p.poly(e, col)
    p.ell(-20, 18, 17, 9, light, -25)
    for x, y, r in ((-39, -80, -8), (27, -80, 8), (-91, -31, -26), (80, -33, 26)):
        p.ell(x, y, 7, 10, light, r)
    return p.done(line=line, lw=11, white=4, wcol="8a6a78" if line == "ffffff" else line)


@lru_cache(None)
def s_star(col):
    p = Pen(200, 200)
    pts = []
    for i in range(8):
        a = TAU * i / 8 - TAU / 4
        r = 78 if i % 2 == 0 else 26
        pts.append((math.cos(a) * r, math.sin(a) * r))
    p.blob([pts], col, 4)
    return p.done(line="ffffff", lw=7, white=0, wcol=None)


@lru_cache(None)
def s_fish(col="5fc9d8", belly="d8f6f4"):
    """びっくり目のさかな（右向き）。"""
    p = Pen(340, 260)
    p.blob([[(-70, 0), (-135, -58), (-118, 0), (-135, 58)]], col, 5)
    p.blob([[(-20, -45), (10, -92), (45, -45)]], col, 5)
    p.ell(15, 0, 100, 58, col)
    p.ell(22, 22, 78, 30, belly)
    p.line([(-20, -28), (-30, 0), (-20, 26)], "ffffff", 5)
    p.line([(-44, -22), (-53, 0), (-44, 20)], "ffffff", 5)
    p.ell(58, -14, 26, 26, "ffffff")
    p.ell(62, -13, 10, 10, "3a2b2b")
    p.ell(104, 14, 11, 14, "e8706a")
    return p.done()


@lru_cache(None)
def s_bell():
    p = Pen(240, 260)
    p.ell(0, -84, 20, 20, "f0b23a")
    p.ell(0, -84, 9, 9, BROWN)
    p.ell(0, 8, 78, 76, "ffcf4d")
    p.shade("e08a2a", -16, -14, 0.7)
    p.line([(-76, 2), (76, 2)], "d98f2b", 9)
    p.ell(0, 38, 13, 13, BROWN)
    p.line([(0, 42), (0, 78)], BROWN, 9)
    p.ell(-32, -30, 20, 11, "fff4c4", -35)
    return p.done()


@lru_cache(None)
def s_anger():
    """まんがの怒りマーク。"""
    p = Pen(260, 260)
    for k in range(4):
        r = math.radians(90 * k + 8)
        a = np.array([(98, 24), (52, 30), (30, 52), (24, 98)], float)
        tt = np.linspace(0, 1, 16)[:, None]
        q = (1 - tt) ** 3 * a[0] + 3 * (1 - tt) ** 2 * tt * a[1] + 3 * (1 - tt) * tt ** 2 * a[2] + tt ** 3 * a[3]
        R = np.array([[math.cos(r), -math.sin(r)], [math.sin(r), math.cos(r)]])
        p.line((q @ R.T).tolist(), "e8232f", 24)
    return p.done(line="ffffff", lw=8, white=0, wcol=None)


@lru_cache(None)
def s_firecat(body="ff9a2e", core="ffe07a"):
    """怒った顔の、耳がある火の玉。"""
    p = Pen(320, 360)
    p.blob([_ell(0, 50, 104, 92), [(-102, 40), (-104, -84), (-22, -30)], [(102, 40), (104, -84), (22, -30)],
            [(-44, -20), (-8, -150), (12, -90), (48, -20)]], body, 7)
    p.blob([_ell(0, 74, 74, 58), [(-40, 40), (4, -60), (42, 40)]], core, 7)
    for s in (-1, 1):
        p.ell(s * 36, 58, 13, 16, BROWN)
        p.ell(s * 36 - 4, 52, 4, 5, "ffffff")
        p.line([(s * 58, 24), (s * 18, 40)], BROWN, 10)
        p.line([(s * 70, 80), (s * 112, 74)], BROWN, 4)
        p.line([(s * 70, 92), (s * 110, 98)], BROWN, 4)
    p.line([(-20, 100), (-10, 88), (0, 98), (10, 88), (20, 100)], BROWN, 7)
    return p.done(line="b8301c", lw=6, white=8, wcol="fff3d6")


@lru_cache(None)
def s_puff():
    """鼻息・湯気のもくもく。"""
    p = Pen(300, 240)
    p.blob([_ell(-60, 16, 52, 46), _ell(0, -16, 64, 60), _ell(62, 14, 54, 48), _ell(0, 34, 86, 38)], "fff6ee", 4)
    p.shade("ff9d86", -10, -14, 0.6)
    return p.done(line="c4483a", lw=5, white=0, wcol=None)


@lru_cache(None)
def s_cloud(col="aebbd0"):
    """耳のある、しょんぼり顔の雲。"""
    p = Pen(520, 320)
    p.blob([_ell(-130, 40, 88, 70), _ell(-55, -5, 92, 88), _ell(55, -5, 92, 88), _ell(130, 40, 88, 70),
            _ell(0, 60, 170, 56), [(-122, -30), (-112, -128), (-34, -72)], [(122, -30), (112, -128), (34, -72)]],
           col, 6)
    p.shade("6f7fa0", -8, -18, 0.6)
    for s in (-1, 1):
        p.line(_ell(s * 48, 18, 19, 13, 0, 15, 165).tolist(), "46506b", 7)
        p.line([(s * 72, -14), (s * 34, -24)], "46506b", 6)
        p.ell(s * 84, 48, 17, 10, "e3b3c2")
    p.line(_ell(0, 64, 13, 11, 0, 195, 345).tolist(), "46506b", 6)
    return p.done(line="5c6886", lw=5, white=8, wcol="e4eaf4")


@lru_cache(None)
def s_tear(col="7fb6e8"):
    p = Pen(160, 220)
    p.blob([_ell(0, 28, 44, 44), [(-36, 6), (0, -84), (36, 6)]], col, 5)
    p.ell(-16, 34, 9, 16, "e6f5ff", 15)
    return p.done(line="4c7fb8", lw=5, white=6, wcol="e4eef8")


@lru_cache(None)
def s_yarn(col="8a8fc4", line="5b5f95", light="b9bde4"):
    p = Pen(260, 260)
    p.ell(0, 0, 88, 88, col)
    for k, (a, c) in enumerate(((0, light), (60, line), (120, light))):
        for o in (-0.55, -0.15, 0.25, 0.62):
            q = _ell(0, 0, 84, 84 * abs(o) + 1, a, 0, 180) if o > 0 else _ell(0, 0, 84, 84 * abs(o) + 1, a, 180, 360)
            if k == 1 and abs(o) > 0.5 or k == 2 and o < 0:
                continue
            p.line(q.tolist(), c, 5)
    return p.done(line="42466f", lw=5, white=8)


@lru_cache(None)
def s_bulb():
    """ねこ耳の電球。"""
    p = Pen(320, 420)
    p.blob([[(-44, 60), (44, 60), (40, 118), (-40, 118)]], "ffe45c", 3)
    p.blob([_ell(0, -20, 110, 106), [(-108, -30), (-104, -166), (-22, -112)], [(108, -30), (104, -166), (22, -112)],
            [(-70, 40), (70, 40), (44, 96), (-44, 96)]], "ffe45c", 7)
    p.shade("ffae2e", -14, -10, 0.55)
    for s in (-1, 1):
        p.blob([[(s * 88, -82), (s * 88, -134), (s * 50, -106)]], "ffb3a0", 4)
        p.ell(s * 40, -16, 11, 15, BROWN)
        p.ell(s * 40 - 3, -22, 4, 5, "ffffff")
        p.ell(s * 68, 14, 15, 9, "ffa98c")
        p.line([(s * 78, 4), (s * 122, -4)], BROWN, 4)
        p.line([(s * 78, 24), (s * 120, 30)], BROWN, 4)
        p.line(_ell(s * 11, 6, 11, 11, 0, 5, 175).tolist(), BROWN, 6)
    p.ell(-52, -72, 22, 12, "fffbe0", -40)
    for i in range(3):
        p.blob([_ell(0, 116 + i * 19, 44 - i * 5, 11)], "b9c6d6" if i % 2 == 0 else "8fa0b5", 1)
    return p.done()


@lru_cache(None)
def s_coin():
    """肉球の刻印が入ったコイン。"""
    p = Pen(260, 260)
    p.ell(0, 0, 104, 104, "f2ae2c")
    p.ell(0, 0, 84, 84, "ffd95a")
    p.ell(0, 0, 84, 84, "e79a1f", 0, 200, 340)
    p.ell(0, 5, 81, 80, "ffd95a")
    pad, toes = _paw_shapes()
    p.blob([e * 0.58 for e in pad], "dd8a1c", 4)
    for e in toes:
        p.poly(e * 0.58, "dd8a1c")
    p.line(_ell(0, 0, 94, 94, 0, 195, 250).tolist(), "fff6c8", 9)
    return p.done(line="8a4f16", lw=6, white=6, wcol="fffbe8")


@lru_cache(None)
def s_note():
    """ねこの顔のお札（実在のお札とは別もの・文字なし）。"""
    p = Pen(420, 250)
    p.blob([[(-168, -84), (168, -84), (168, 84), (-168, 84)]], "a9dd8e", 5)
    p.blob([[(-150, -67), (150, -67), (150, 67), (-150, 67)]], "e9f9d6", 4)
    p.blob([_ell(0, 10, 50, 42), [(-49, 8), (-46, -54), (-8, -26)], [(49, 8), (46, -54), (8, -26)]], "6fb765", 4)
    for s in (-1, 1):
        p.ell(s * 19, 6, 6, 8, "f4ffe8")
        p.line([(s * 34, 18), (s * 62, 14)], "3f7d43", 4)
        p.line([(s * 34, 28), (s * 60, 32)], "3f7d43", 4)
        pad, toes = _paw_shapes()
        for e in pad + toes:
            p.poly(e * 0.27 + (s * 110, 4), "8ccf7c")
    p.line([(-10, 24), (-5, 29), (0, 23), (5, 29), (10, 24)], "f4ffe8", 4)
    return p.done(line="3f7d43", lw=5, white=7)


@lru_cache(None)
def s_arm():
    """招き猫の手。下が切れて見える長い腕。"""
    p = Pen(360, 760)
    p.blob([[(-78, -120), (78, -120), (92, 372), (-92, 372)], _ell(0, -190, 118, 112)], "fffaf0", 12)
    p.shade("e8b98e", -16, -8, 0.55)
    for x in (-40, 0, 40):
        p.line([(x, -298), (x * 0.95, -262)], "d9b79c", 6)
    pad, toes = _paw_shapes()
    p.blob([e * 0.66 + (0, -166) for e in pad], "ff9fae", 5)
    for e in toes:
        p.poly(e * 0.66 + (0, -176), "ff9fae")
    p.blob([[(-96, 60), (96, 60), (98, 112), (-98, 112)]], "e8433f", 5)
    p.ell(0, 100, 38, 37, "ffcf4d")
    p.line([(-36, 98), (36, 98)], "d98f2b", 6)
    p.ell(0, 114, 6, 6, BROWN)
    p.line([(0, 116), (0, 134)], BROWN, 5)
    return p.done(lw=6, white=9)


@lru_cache(None)
def s_heart(col, light, ears=True):
    """耳のはえたハート。"""
    p = Pen(320, 320)
    sh = [_ell(-50, -22, 62, 60, -35), _ell(50, -22, 62, 60, 35),
          [(-60, -30), (60, -30)] + [(q * 109, 0 + 118 * (1 - abs(q) ** 1.55) ** 0.9) for q in np.linspace(1, -1, 41)]]
    if ears:
        sh += [[(-112, -34), (-104, -128), (-52, -70)], [(112, -34), (104, -128), (52, -70)]]
    p.blob(sh, col, 6)
    if ears:
        for s in (-1, 1):
            p.blob([[(s * 97, -68), (s * 97, -105), (s * 73, -80)]], light, 3)
            p.line(_ell(s * 34, 4, 14, 12, 0, 190, 350).tolist(), "8d3352", 6)
            p.ell(s * 58, 20, 13, 8, light)
            p.line(_ell(s * 8, 18, 8, 8, 0, 5, 175).tolist(), "8d3352", 5)
    p.ell(-54, -42, 18, 10, "ffffff", -40)
    return p.done(line="ffffff", lw=9, white=0, wcol=None)


@lru_cache(None)
def s_shadowcat(eye="ffe36b", half=False):
    """暗がりのねこの影と光る目。"""
    p = Pen(340, 300)
    p.blob([_ell(0, 40, 124, 98), [(-122, 20), (-116, -110), (-24, -50)], [(122, 20), (116, -110), (24, -50)]],
           "2b1d45", 6)
    for s in (-1, 1):
        p.ell(s * 50, 34, 31, 4 if half else 30, eye)
        if not half:
            p.ell(s * 50, 34, 8, 22, "1b1230")
            p.ell(s * 50 - 10, 22, 6, 7, "ffffff")
    return p.done(line="4d3a73", lw=4, white=0, wcol=None)


@lru_cache(None)
def s_wisp():
    """耳のある、泣きそうな人魂。"""
    p = Pen(300, 320)
    p.blob([_ell(0, 20, 78, 72), [(-76, 10), (-72, -84), (-14, -42)], [(76, 10), (72, -84), (14, -42)],
            [(-50, 60), (50, 66), (74, 134), (20, 104)]], "bfe6f5", 7)
    p.shade("7a8fd8", -10, -12, 0.55)
    for s in (-1, 1):
        p.ell(s * 28, 14, 9, 12, "3c3766")
        p.ell(s * 28 - 3, 9, 3, 4, "ffffff")
    p.line([(-13, 48), (-6, 42), (0, 48), (6, 42), (13, 48)], "3c3766", 5)
    return p.done(line="5e66ad", lw=5, white=7, wcol="e9f4ff")


# ---------------------------------------------------------------- 背景の下地
@lru_cache(None)
def _polar(cx, cy, div=4):
    x, y = _grid(div)
    return np.hypot(x - cx, y - cy), np.arctan2(y - cy, x - cx)


def _rays(ang, n, rot, soft=0.35):
    """なめらかな放射の帯 0..1。"""
    return _smooth(-soft, soft, np.cos(ang * n + rot))


# ---------------------------------------------------------------- 1. うれしい
PAWCOL = [("ff8fb1", "ffd9e5"), ("ffb347", "ffe7bf"), ("ffd84a", "fff6c4"), ("7fd98a", "d8f7d6"),
          ("6cc5f5", "d6f0ff"), ("b69af0", "e9defd")]


def fx_ureshii(t):
    r, a = _polar(960, 760)
    hue = r / 1150 - t * 0.42 + 0.05 * np.sin(a * 3 + t * 1.3) + 0.10 * np.cos(a)
    amp = 0.27 * _smooth(120, 900, r) + 0.05
    base = 0.80 + 0.03 * math.sin(t * TAU * 1.6)
    img = np.dstack([base + amp * np.cos(TAU * (hue + ph)) for ph in (2 / 3, 1 / 3, 0)])
    ray = _smooth(-1, 1, np.cos(a * 14 + t * 0.9)) * _smooth(100, 700, r) * 0.13
    glow = np.exp(-(r / (430 + 40 * math.sin(t * TAU * 1.6))) ** 2) * 0.65
    img = _mix(img, (1, 1, 1), np.clip(ray + glow + max(0, 0.8 - t * 5), 0, 1))
    out = _up(img)
    # 奥：小さい肉球がまっすぐ上へ
    for i in range(20):
        per = 1.5 + _rnd(i, 1) * 0.7
        tt = t - _rnd(i, 2) * 0.9 + 0.05
        if tt < 0:
            continue
        c, u = divmod(tt, per)
        u /= per
        x = 40 + 1840 * ((i * 0.618 + c * 0.37) % 1)
        y = H + 70 - 1250 * (1 - (1 - u) ** 1.7)
        _put(out, s_paw(*PAWCOL[(i + int(c)) % 6]), x + 26 * math.sin(tt * 4 + i), y,
             0.26 + 0.12 * _rnd(i, 3), 22 * math.sin(tt * 3 + i), al=0.85 * _clip01((1 - u) * 5))
    for i in range(12):
        x, y = 60 + 1800 * ((i * 0.618) % 1), 90 + 820 * _rnd(i, 7)
        tw = max(0, math.sin(t * 5 + i * 1.9))
        _put(out, s_star("fff6b8"), x, y, 0.42 * tw * _ease(t, 0.3), 20 * math.sin(t * 2 + i))
    # 手前：大きい肉球がポンポン飛び出して落ちる（左右の端が高い）
    g = 2700.0
    for i in range(22):
        side = abs((i + 0.5) / 22 - 0.5) * 2
        hgt = 330 + 500 * side * (0.6 + 0.4 * _rnd(i, 4)) + 260 * _rnd(i, 5)
        v = math.sqrt(2 * g * hgt)
        per = 2 * v / g + 0.12
        tt = t - (0.10 * _rnd(i, 6) if i % 2 == 0 else 0.16 + 0.5 * _rnd(i, 6)) + 0.05
        if tt < 0:
            continue
        c, u = divmod(tt, per)
        x = 50 + 1820 * (i + 0.5) / 22 + 90 * (_rnd(i, 8, c) - 0.5) + 70 * (_rnd(i, 9) - 0.5) * u
        y = H + 110 - v * u + g * u * u / 2
        st = 1 + 0.12 * math.exp(-u * 6)
        _put(out, s_paw(*PAWCOL[(i * 5 + int(c) * 2) % 6]), x, y, (0.55 + 0.38 * _rnd(i, 10)) * st,
             (_rnd(i, 11) - 0.5) * 70 + (_rnd(i, 12) - 0.5) * 110 * u)
    return _finish(out)


# ---------------------------------------------------------------- 2. びっくり
@lru_cache(None)
def _headmap(cx, cy, div=2):
    """ねこの顔の形をした「距離」（輪郭の上で 1）。"""
    th = np.linspace(-math.pi, math.pi, 1441)
    rr = 1 / np.sqrt((np.cos(th) / 1.12) ** 2 + (np.sin(th) / 0.98) ** 2)
    for tip in (-TAU / 4 - 0.72, -TAU / 4 + 0.72):
        rr = np.maximum(rr, 1.56 - 1.35 * np.abs(th - tip))
    k = np.ones(25) / 25
    rr = np.convolve(np.pad(rr, 12, mode="edge"), k, "valid")
    r, a = _polar(cx, cy, div)
    return (r / np.interp(a, th, rr)).astype(np.float32)


def fx_bikkuri(t):
    d = _headmap(960, 660)
    band = 185.0
    ph = d / band - (3.2 * (1 - math.exp(-7 * t)) + 0.9 * t)
    tri = np.abs((ph % 2) - 1)                      # 0..1..0
    m = _smooth(0.5 - 0.02, 0.5 + 0.02, tri)
    edge = 1 - _smooth(0.05, 0.075, np.abs(tri - 0.5))
    img = _mix(_c("ffe14a"), _c("fff7c2"), m)
    img = _mix(img, _c("ffb52e"), edge * 0.75 * _smooth(200, 700, d))
    img = _mix(img, (1, 1, 1), np.exp(-(d / 330) ** 2) * 0.7 + max(0, 0.9 - t * 7))
    out = _up(np.clip(img, 0, 1))
    # 端から中へ向かう、先の丸い集中線（3 コマごとに少し揺れる）
    k = int(t * 10)
    pl = []
    for i in range(30):
        a = TAU * (i + 0.35 * _rnd(i, 21) + 0.12 * _rnd(i, k)) / 30
        ca, sa = math.cos(a), math.sin(a)
        rin = (730 + 170 * _rnd(i, 22, k)) * (1.5 - 0.5 * _ease(t, 0.22)) * (1 - 0.18 * abs(sa))
        w = 22 + 18 * _rnd(i, 23)
        n = np.array([-sa, ca])
        o = np.array([960, 600])
        p0, p1 = o + np.array([ca, sa]) * rin, o + np.array([ca, sa]) * 1350
        tipa = np.linspace(-math.pi / 2, math.pi / 2, 7)
        tip = [p0 - np.array([ca, sa]) * 6 * math.cos(q) - n * 6 * math.sin(q) for q in tipa[::-1]]
        pl.append((tip + [p1 - n * w, p1 + n * w][::1], "33bfc7" if i % 2 else "ff7f6b"))
    out = _polys(out, pl)
    # さかなと鈴がポーンと弾け出て、左右でブルブル
    items = [(-700, -40, 0.95, 0, 1), (720, -110, 0.95, 0, 0), (-560, 300, 0.72, 1, 0), (590, 290, 0.75, 1, 1),
             (-790, -330, 0.62, 1, 1), (800, 250, 0.72, 0, 0), (-820, 270, 0.78, 0, 1), (790, -380, 0.6, 1, 0)]
    for i, (dx, dy, sc, kind, fl) in enumerate(items):
        tt = t - 0.02 * i
        e = _pop(tt, 0.34, 2.2)
        sh = 9 * math.exp(-0.5 * t)
        x = 960 + dx * e + sh * math.sin(t * 62 + i * 2)
        y = 640 + dy * e - 40 * abs(math.sin(t * 5.5 + i)) * _ease(tt - 0.3, 0.3)
        rot = 14 * math.sin(t * 24 + i) if kind else (-1 if dx > 0 else 1) * 16 + 10 * math.sin(t * 13 + i)
        sp = s_bell() if kind else s_fish() if i % 4 else s_fish("ff9f8a", "ffe9dc")
        _put(out, sp, x, y, sc * (0.4 + 0.6 * e), rot, sx=1 if kind or dx > 0 else -1)
    return _finish(out)


# ---------------------------------------------------------------- 3. おこ
def _flame(t, base, hgt, n, seed, sway, grow):
    """ねこ耳みたいな三角が並ぶ炎の輪郭。両端ほど高い。"""
    pts = [(-20, H + 20)]
    wd = (W + 200) / n
    for i in range(n):
        x0 = -100 + i * wd
        cx = x0 + wd / 2
        side = min(1.0, abs(cx - 960) / 900)
        h = hgt * (0.42 + 0.75 * side) * (0.72 + 0.28 * math.sin(t * (9 + 4 * _rnd(seed, i)) + 6 * _rnd(seed, i, 1)))
        h *= 0.8 + 0.4 * _rnd(seed, i, 2)
        dx = sway * math.sin(t * 7 + i * 1.7 + seed)
        for u in np.linspace(0, 1, 25)[:-1]:
            v = abs(2 * u - 1)
            f = 0.62 * (1 - v ** 0.8) + 0.38 * (0.5 + 0.5 * math.cos(math.pi * v))
            pts.append((x0 + wd * u + dx * f * f * 1.6 + 12 * math.sin(f * 7 - t * 13 + i) * f, H - (base + h * f) * grow))
    pts.append((W + 20, H + 20))
    return pts


def _claw(x, y, ang, ln, w, p, q):
    """爪あと 1 本。p は伸び具合、q は後ろからの消え具合。"""
    u = np.linspace(q, max(p, q + 1e-3), 20)
    ca, sa = math.cos(ang), math.sin(ang)
    bow = 46 * np.sin(u * math.pi)
    cx, cy = x + ln * u * ca - bow * sa, y + ln * u * sa + bow * ca
    wd = w * np.sin(np.pi * np.clip((u - q) / max(p - q, 1e-3), 0, 1)) ** 0.7
    return np.concatenate([np.stack([cx - sa * wd, cy + ca * wd], 1), np.stack([cx + sa * wd, cy - ca * wd], 1)[::-1]])


def fx_oko(t):
    r, a = _polar(960, 700)
    sh = 10 * math.exp(-2.2 * t) + 2.5
    jx, jy = sh * math.sin(t * 71), sh * math.cos(t * 83)
    m = _smooth(150, 1150, r)
    img = _mix(_c("ff8d5c"), _c("cf2b32"), m)
    img = _mix(img, _c("a81a2c"), _rays(a, 11, t * 1.4 + 0.05 * np.sin(r / 60 - t * 9), 0.8) * m * 0.38)
    img = _mix(img, _c("ffd08a"), np.exp(-(r / 420) ** 2) * (0.45 + 0.15 * math.sin(t * 14)))
    img = _mix(img, _c("fff0c8"), np.full_like(r, max(0, 0.8 - t * 6)))
    out = _up(img)
    pl = []
    for k in range(4):                               # 爪でガリッ（左右交互）
        tt = t - (0.03 + k * 0.62)
        if not 0 <= tt < 0.75:
            continue
        p, q = _ease(tt, 0.14), _clip01((tt - 0.45) / 0.3) ** 1.5
        if q > 0.8:
            continue
        lf = k % 2 == 0
        for j in range(3):
            x = (120 + j * 105) if lf else (1800 - j * 105)
            for w, col in ((25, "7d1226"), (13, "ffe9c9")):
                pl.append((_claw(x + (190 if lf else -190), 150 + j * 34, math.radians(116 if lf else 64), 640 - j * 40, w, p, q), col))
    gr = _pop(t, 0.28, 1.6)
    pl += [(_flame(t, 70, 420, 9, 1, 40, gr), "e8432c"),
           (_flame(t + 3, 40, 320, 11, 2, 34, gr), "ff8a2b"),
           (_flame(t + 7, 16, 215, 13, 3, 26, gr), "ffd34f")]
    out = _polys(out, pl)
    for s in (-1, 1):                                # 湯気が左右へフンッ
        for j in range(3):
            tt = t - j * 0.222
            if tt < 0:
                continue
            u = (tt * 1.5) % 1
            e = 1 - (1 - u) ** 2
            _put(out, s_puff(), 960 + s * (400 + 330 * e), 500 - 50 * e, 0.35 + 0.6 * e, s * 10,
                 al=_clip01((1 - u) * 3))
    for i, (x, y, sc) in enumerate(((235, 240, 1.0), (1690, 215, 1.1), (500, 330, 0.55), (1425, 320, 0.58))):
        e = _pop(t - 0.05 - 0.06 * i, 0.24, 2.6)
        _put(out, s_anger(), x + jx, y + jy, sc * e * (1 + 0.13 * math.sin(t * 15 + i)), 8 * math.sin(t * 8 + i))
    for i, (x, sc) in enumerate(((175, 0.9), (1745, 0.9), (440, 0.62), (1480, 0.62))):
        e = _pop(t - 0.08 - 0.07 * i, 0.3, 2.2)
        hop = abs(math.sin(t * 8.5 + i * 1.3))
        _put(out, s_firecat(), x, H + 200 - e * (330 if sc > 0.8 else 270) - 46 * hop, sc * (0.96 + 0.07 * hop),
             7 * math.sin(t * 17 + i))
    return _finish(out)


# ---------------------------------------------------------------- 4. がっかり
def fx_gakkari(t):
    x, y = _grid(4)
    r, _ = _polar(960, 640)
    v = y / H
    img = _mix(_c("5f7296"), _c("a9bacf"), _smooth(0.05, 0.95, v))
    img = _mix(img, _c("c9d5e2"), np.exp(-(r / 430) ** 2) * 0.55)
    # 上からどんより縦線
    n = 34
    col = np.floor(x / W * n)
    ln = np.array([_rnd(i, 41) for i in range(n)], np.float32)[np.clip(col, 0, n - 1).astype(int)]
    fr = np.abs((x / W * n) % 1 - 0.5)
    side = _smooth(200, 900, np.abs(x - 960))
    drop = _pop(t, 0.35, 1.2)
    bot = (230 + 330 * ln * (0.5 + side) + 16 * np.sin(t * 2.2 + col)) * drop
    line = (1 - _smooth(0.10, 0.18, fr)) * (1 - _smooth(bot * 0.35, bot + 1, y))
    img = _mix(img, _c("3f4d74"), line * (0.20 + 0.4 * side))
    out = _up(img)
    # 水たまり
    pud = [(_ell(960, 1130, 1150 * _ease(t, 0.5), 175), "8fa6c6"), (_ell(960, 1140, 1050 * _ease(t, 0.5), 140), "9fb5d1")]
    im = (np.clip(out, 0, 1) * 255).astype(np.uint8)
    for p, c in pud:
        cv2.fillPoly(im, [np.round(p * 16).astype(np.int32)], _c8(c), cv2.LINE_AA, 4)
    drops = []
    for i in range(24):
        per = 1.0 + 0.5 * _rnd(i, 42)
        tt = t + 0.12 - 0.85 * _rnd(i, 43) * (i > 8)
        if tt < 0:
            continue
        c, u = divmod(tt, per)
        px = 40 + 1840 * ((i * 0.618 + 0.29 * c) % 1)
        gy = 985 + 70 * _rnd(i, 44)
        fall = u / (per * 0.72)
        if fall < 1:
            drops.append((px, 170 + (gy - 170) * fall ** 1.7, 0.30 + 0.3 * _rnd(i, 45)))
        else:
            q = (u - per * 0.72) / (per * 0.28)
            for s in (1, 0.55):
                cv2.ellipse(im, (int(px * 16), int(gy * 16)), (int((20 + 95 * q) * s * 16), int((6 + 22 * q) * s * 16)),
                            0, 0, 360, _c8("dbe7f3"), max(1, int(6 * (1 - q))), cv2.LINE_AA, 4)
    # しょんぼり転がっていく毛糸玉
    yx = 60 + 330 * _ease(t, 2.2) + 14 * t
    xs = np.linspace(-20, yx, 50)
    ys = 1015 + 12 * np.sin(xs / 46) * np.clip((yx - xs) / 90, 0, 1)
    pts = np.round(np.stack([xs, ys], 1) * 16).astype(np.int32)
    cv2.polylines(im, [pts], False, _c8("42466f"), 15, cv2.LINE_AA, 4)
    cv2.polylines(im, [pts], False, _c8("a4a8d8"), 7, cv2.LINE_AA, 4)
    out = im.astype(np.float32) * (1 / 255)
    for px, py, sc in drops:
        _put(out, s_tear(), px, py, sc)
    _put(out, s_yarn(), yx, 955, 0.82, yx * 1.1)
    # 耳つきの雲が重たく落ちてくる
    for i, (cx, cy, sc) in enumerate(((250, 215, 0.98), (1670, 205, 1.02), (675, 70, 0.62), (1255, 62, 0.6))):
        e = _pop(t - 0.03 * i, 0.36, 2.0)
        _put(out, s_cloud(), cx + 14 * math.sin(t * 1.3 + i), -260 + (cy + 260) * e + 10 * math.sin(t * 2 + i), sc,
             2.5 * math.sin(t * 1.7 + i), al=1 if i < 2 else 0.75)
    return _finish(out)


# ---------------------------------------------------------------- 5. ひらめき
def fx_hirameki(t):
    r, a = _polar(960, 620)
    on = _ease(t - 0.07, 0.3)
    ray = _rays(a, 12, -t * 0.9, 0.12)
    lit = _mix(_c("7fd6ee"), _c("a6e5f4"), ray)
    lit = _mix(lit, _c("fff9d2"), np.exp(-(r / 560) ** 2) * (0.92 + 0.08 * math.sin(t * 6)))
    dark = _mix(_c("3d4f94"), _c("24306a"), _smooth(100, 1100, r))
    R = 1500 * on
    m = 1 - _smooth(R - 60, R + 1, r) if on > 0 else np.zeros_like(r)
    img = _mix(dark, lit, m)
    if 0 < on < 1:
        img = _mix(img, _c("ffe45c"), np.exp(-((r - R) / 60) ** 2))
    out = _up(img)
    # 肉球の足あとがトコトコ（下のすみ → 電球の下へ）
    for s in (-1, 1):
        for i in range(8):
            tt = t - 0.12 - 0.13 * i
            u = i / 7
            px = 960 + s * (400 + 470 * u ** 0.8)
            py = 1035 - 300 * u ** 1.6
            off = 32 if i % 2 else -32
            fade = 1 - 0.45 * _clip01((t - 1.7 - 0.05 * i) / 0.5)
            _put(out, s_paw("3f9fc4", "8fd3e8"), px + s * off * 0.5, py + off, 0.36 * _pop(tt, 0.18, 2.6),
                 s * (70 - 55 * u), al=fade * 0.95)
    for i in range(16):
        an = TAU * i / 16 + 0.2
        e = _ease(t - 0.12, 0.6)
        d = (330 + 560 * _rnd(i, 51)) * e + 40 * t
        x, y = 960 + math.cos(an) * d * 1.25, 600 + math.sin(an) * d * 0.72
        _put(out, s_star(("fff1a0", "ffffff", "ffc9b8")[i % 3]), x, y,
             (0.30 + 0.3 * _rnd(i, 52)) * _pop(t - 0.12, 0.3) * (0.7 + 0.3 * math.sin(t * 7 + i * 2)), 45 * t + i * 20)
    # 電球と、まわりのピカピカ線
    bulbs = ((315, 440, 1.0, -8), (1605, 440, 1.0, 8))
    pl = []
    for bx, by, sc, _ in bulbs:
        for i in range(11):
            an = math.radians(-205 + 230 * i / 10)
            b = _pop(t - 0.16, 0.22, 2) * (1 + 0.10 * math.sin(t * 11 + (i % 2) * 3.1))
            r0, r1 = 186 * b, (238 if i % 2 else 268) * b
            if b <= 0:
                continue
            for w, c, e in ((15, BROWN, 6), (9, "ffe45c", 0)):
                n = np.array([-math.sin(an), math.cos(an)])
                d = np.array([math.cos(an), math.sin(an)])
                o = np.array([bx, by - 22])
                cap0 = [o + d * (r0 - w * math.cos(q)) + n * w * math.sin(q) for q in np.linspace(-1.57, 1.57, 8)]
                cap1 = [o + d * (r1 + w * math.cos(q)) + n * w * math.sin(q) for q in np.linspace(1.57, -1.57, 8)]
                pl.append((cap0 + cap1, c))
    if pl:
        out = _polys(out, pl)
    for bx, by, sc, rot in bulbs:
        e = _pop(t - 0.05, 0.26, 2.8)
        _put(out, s_bulb(), bx, by - 10 * abs(math.sin(t * 5)), sc * e, rot + 6 * math.sin(t * 5))
    return _finish(out)


# ---------------------------------------------------------------- 6. 大もうけ
def fx_oomouke(t):
    r, a = _polar(960, 760)
    img = _mix(_c("3fb27a"), _c("1f8a63"), _smooth(200, 1200, r))
    img = _mix(img, _c("8ad98f"), _rays(a, 9, t * 0.7, 0.18) * 0.42)
    img = _mix(img, _c("fff2b0"), np.exp(-(r / (500 + 25 * math.sin(t * 9))) ** 2) * 0.85)
    img = _mix(img, _c("fff6c8"), np.full_like(r, max(0, 0.9 - t * 6)))
    out = _up(img)
    for i in range(10):
        tw = max(0, math.sin(t * 6 + i * 2.1))
        sd = -1 if i % 2 else 1
        _put(out, s_star("fffbd8"), 960 + sd * (420 + 500 * _rnd(i, 70)), 120 + 760 * _rnd(i, 71), 0.5 * tw * _ease(t), 15 * i)
    # お札がひらひら
    for i in range(9):
        per = 2.3 + 0.8 * _rnd(i, 61)
        tt = t + per * (((i * 4) % 9 + 0.5) / 9)
        c, u = divmod(tt, per)
        x = 90 + 1740 * ((i / 9 + c * 0.41 + 0.05 + 0.06 * _rnd(i, 60)) % 1)
        y = -150 + 1350 * (u / per)
        fl = math.sin(tt * 5 + i * 1.7)
        # 最初の 0.3 秒は上から勢いよく入る
        y -= 700 * (1 - _ease(t, 0.35))
        _put(out, s_note(), x + 60 * math.sin(tt * 2.6 + i), y, 0.62 + 0.16 * _rnd(i, 63), 24 * fl,
             sx=0.55 + 0.45 * abs(math.cos(tt * 3.1 + i)))
    # 左右の下から噴き出すコイン
    g = 2600.0
    for i in range(30):
        s = -1 if i % 2 else 1
        hgt = 420 + 560 * _rnd(i, 64)
        v = math.sqrt(2 * g * hgt)
        per = 2 * v / g + 0.1
        tt = t + 0.05 - (0.045 * i if i < 12 else 0.2 + 0.05 * i)
        if tt < 0:
            continue
        c, u = divmod(tt, per)
        x = 960 + s * (600 + 260 * _rnd(i, 65, c)) + s * (420 * _rnd(i, 66, c) - 190) * u
        _put(out, s_coin(), x, H + 60 - v * u + g * u * u / 2, 0.42 + 0.26 * _rnd(i, 67),
             20 * math.sin(tt * 3 + i), sx=math.cos(tt * (7 + 4 * _rnd(i, 68)) + i))
    # 招き猫の手（おいでおいで）
    for s in (-1, 1):
        e = _pop(t - 0.02, 0.34, 1.8)
        _put(out, s_arm(), 960 + s * 640, H + 560 - 640 * e, 0.98, s * (7 + 9 * math.sin(t * 9 + (s > 0) * 1.2)),
             anchor=(0, 300))
    # コインの山がせり上がる
    e = _pop(t - 0.05, 0.4, 1.3) + 0.10 * min(t, 3)
    for row in (2, 1, 0):
        for i in range(17):
            x = 12 + i * 118 + (row % 2) * 59
            side = abs(x - 960) / 960
            top = 95 * row * (0.35 + 1.1 * side)
            y = H + 175 - (145 + 45 * side + top) * e + 5 * math.sin(t * 13 + i * 2 + row)
            _put(out, s_coin(), x, y, 0.62, (_rnd(i, row, 69) - 0.5) * 50)
    return _finish(out)


# ---------------------------------------------------------------- 7. ときめき
@lru_cache(None)
def _heartmap(cx, cy, div=2):
    x, y = _grid(div)
    th = np.linspace(0, TAU, 1500)
    hx = 16 * np.sin(th) ** 3 / 16
    hy = -(13 * np.cos(th) - 5 * np.cos(2 * th) - 2 * np.cos(3 * th) - np.cos(4 * th)) / 16
    an, rr = np.arctan2(hy, hx), np.hypot(hx, hy)
    o = np.argsort(an)
    g = np.linspace(-math.pi, math.pi, 1440, endpoint=False)
    k = np.hanning(121)                              # 上のくぼみを丸くする
    q = np.interp(g, an[o], rr[o], period=TAU)
    q = np.convolve(np.pad(q, 60, mode="wrap"), k / k.sum(), "valid")
    r, a = _polar(cx, cy, div)
    return (r / np.interp(a, g, q, period=TAU)).astype(np.float32)


def fx_tokimeki(t):
    d = _heartmap(960, 640)
    beat = math.exp(-((t * 1.7) % 1) * 5) + 0.6 * math.exp(-((t * 1.7 - 0.22) % 1) * 6)
    ph = d / 210 - (2.2 * (1 - math.exp(-5 * t)) + 0.55 * t) - 0.10 * beat
    tri = np.abs((ph % 2) - 1)
    m = _smooth(0.40, 0.60, tri)
    img = _mix(_c("ffb6cf"), _c("ffcfde"), m)
    img = _mix(img, _c("e9a6e6"), _smooth(500, 1500, d) * 0.55)
    img = _mix(img, _c("fff4ee"), np.exp(-(d / (360 + 50 * beat)) ** 2) * 0.9)
    img = _mix(img, (1, 1, 1), np.full_like(d, max(0, 0.8 - t * 5)))
    out = _up(img)
    for i in range(12):
        tw = max(0, math.sin(t * 4.2 + i * 1.7))
        _put(out, s_star("fff3c9"), 60 + 1800 * ((i * 0.618 + 0.2) % 1), 100 + 850 * _rnd(i, 84), 0.38 * tw * _ease(t), 12 * i)
    cols = (("ff6f9c", "ffc2d4"), ("ff9fbd", "ffe1ea"), ("d98be8", "f3d3f8"), ("ff8a80", "ffd2cc"))
    for i in range(20):                              # シャボン玉のように小さいハート
        per = 2.2 + _rnd(i, 81)
        tt = t + 1.6 * _rnd(i, 82)
        c, u = divmod(tt, per)
        u /= per
        x = 40 + 1840 * ((i * 0.618 + c * 0.31) % 1)
        _put(out, s_heart(*cols[i % 4], False), x + 34 * math.sin(tt * 2.4 + i), H + 80 - 1240 * u,
             (0.17 + 0.14 * _rnd(i, 83)) * _pop(t, 0.3), 16 * math.sin(tt * 2 + i), al=0.8)
    spots = ((150, 760, .85), (1770, 730, .9), (330, 400, .72), (1600, 380, .7), (480, 900, .78), (1450, 910, .74),
             (110, 230, .55), (1810, 200, .52))
    for i, (x, y, sc) in enumerate(spots):
        e = _pop(t - 0.045 * i, 0.42, 2.0)
        b = 1 + 0.10 * beat * (1 if i % 2 else 0.7)
        px = x + 34 * math.sin(t * 2.1 + i * 1.4)
        py = H + 180 - (H + 180 - y) * e - 46 * t + 12 * math.sin(t * 3 + i)
        _put(out, s_heart(*cols[i % 4]), px, py, sc * b, 13 * math.sin(t * 2.1 + i * 1.4 + 0.8))
    return _finish(out)


# ---------------------------------------------------------------- 8. ぜつぼう
def fx_zetsubou(t):
    r, a = _polar(960, 640)
    k = _ease(t, 0.35)
    sw = _rays(a, 5, np.log(r + 60) * 5.5 - t * 2.6, 0.9)
    m = _smooth(180, 1050, r)
    img = _mix(_c("6d55a0"), _c("231741"), m)
    img = _mix(img, _c("4b3680"), sw * 0.42)
    rad = 1500 - 980 * k + 18 * math.sin(t * 3)
    img = _mix(img, _c("140c2a"), _smooth(rad * 0.75, rad * 1.7, r) * 0.6)
    img = _mix(img, _c("d9d2f4"), np.exp(-(r / 400) ** 2) * (0.42 + 0.05 * math.sin(t * 11)))
    if t < 0.12:
        img = _mix(img, (1, 1, 1), np.full_like(r, 0.75 * (1 - t / 0.12)))
    out = _up(img)
    cats = ((170, 300, .95), (1750, 270, 1.0), (430, 150, .6), (1500, 130, .62), (120, 660, .85), (1800, 640, .85),
            (380, 480, .62), (1545, 470, .6), (190, 960, 1.0), (1730, 965, 1.0), (640, 330, .42), (1290, 320, .42))
    for i, (x, y, sc) in enumerate(cats):
        tt = t - 0.02 - 0.03 * i
        e = _pop(tt, 0.22, 2.4)
        cyc = (t * 0.8 + _rnd(i, 91)) % 1
        blink = cyc > 0.93 and tt > 0.3
        lean = (960 - x) * 0.028 * _ease(tt, 2.5)
        _put(out, s_shadowcat(("ffe36b", "8ff0d2", "ffa6c9")[i % 3], blink), x + lean, y + 7 * math.sin(t * 2.4 + i),
             sc * e, 5 * math.sin(t * 1.9 + i * 2), al=1 if sc > 0.5 else 0.7)
    for i in range(4):
        s = -1 if i % 2 else 1
        an = t * 1.5 * s + i * 1.6
        e = _ease(t - 0.1, 0.4)
        _put(out, s_wisp(), 960 + s * (560 - 40 * (i // 2)) + 45 * math.sin(an), (735 if i < 2 else 950) + 35 * math.cos(an * 1.3) + 260 * (1 - e),
             0.55 + 0.1 * (i % 3), 12 * math.sin(an * 1.7), sx=s, al=0.92 * e)
    return _finish(out)


EFFECTS = {
    "ureshii": (fx_ureshii, "虹色にふんわり光って、下から肉球がポンポン飛び出す", "うれしい・やった"),
    "bikkuri": (fx_bikkuri, "黄色いねこ顔の波紋がドンと広がり、さかなと鈴が弾け飛ぶ", "びっくり・ショック"),
    "oko": (fx_oko, "ねこ耳みたいな炎と怒った火の玉、爪あと、フンッという湯気", "おこ・怒り"),
    "gakkari": (fx_gakkari, "耳つきのしょんぼり雲が落ちてきて、涙の雨と転がる毛糸玉", "がっかり・かなしい"),
    "hirameki": (fx_hirameki, "暗い部屋がパッと明るくなり、ねこ耳の電球がピカッ", "ひらめき・なるほど"),
    "oomouke": (fx_oomouke, "肉球コインが噴き出し、ねこのお札が舞い、招き猫の手がおいでおいで", "大もうけ・お金"),
    "tokimeki": (fx_tokimeki, "耳のはえたハートがふわふわ浮かび、背景がドキドキ脈打つ", "うっとり・ときめき"),
    "zetsubou": (fx_zetsubou, "まわりが暗くなり、暗がりでねこの目がいくつも光る", "絶望・ゾッとする"),
}
