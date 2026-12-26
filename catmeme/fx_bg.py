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
    keep = cv2.cvtColor(1 - q[..., 3], cv2.COLOR_GRAY2BGR)
    out[y0:y1, x0:x1] = cv2.add(cv2.multiply(d, keep), cv2.cvtColor(q, cv2.COLOR_BGRA2BGR))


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


# ---------------------------------------------------------------- 派手さの部品
def _beat(t, hz=2.4, k=3.5):
    """1 秒に hz 回、ドクンと立ち上がって下がる 0..1（画面全体の点滅にならない弱さで使う）。"""
    u = (t * hz) % 1
    return min(1.0, u / 0.12) * math.exp(-max(0, u - 0.12) * k)


def _upz(img, z=1.0, dx=0.0, dy=0.0, cx=960, cy=640):
    """下地を拡大してから、(cx,cy) を中心にズーム・ゆれを付ける。"""
    k = W / img.shape[1]
    M = np.float32([[k * z, 0, cx - cx * z + dx + (k * z - 1) / 2], [0, k * z, cy - cy * z + dy + (k * z - 1) / 2]])
    return cv2.warpAffine(img.astype(np.float32), M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


def _burst(out, tau, x, y, sprs, n, dist, sc, seed, life=0.8, grav=500, spin=300):
    """(x,y) から花火のようにはじける。tau は、はじけてからの秒数。"""
    if not 0 <= tau < life:
        return
    e = 1 - math.exp(-6 * tau)
    k = (1 - tau / life) ** 0.6 * min(1, 0.4 + tau * 8)
    for j in range(n):
        a = TAU * (j + 0.5 * _rnd(seed, j)) / n
        d = dist * (0.65 + 0.5 * _rnd(seed, j, 1)) * e
        _put(out, sprs[j % len(sprs)], x + math.cos(a) * d, y + math.sin(a) * d + grav * tau * tau,
             sc * (0.7 + 0.6 * _rnd(seed, j, 2)) * k, spin * tau * (1 if j % 2 else -1) + 40 * j)


def _fly(out, t, sprs, n, seed, per=1.15, smax=2.0, rot=160, cy=600, spread=0.62, flat=False):
    """奥からカメラへ向かって大きくなりながら、左右へ飛び出していく（手前の層）。"""
    for i in range(n):
        p = per * (0.85 + 0.35 * _rnd(seed, i))
        tt = t + 0.06 - p * i / n
        if tt < 0:
            continue
        c, u = divmod(tt / p, 1)
        side = 1 if (i + int(c)) % 2 else -1
        a = (_rnd(seed, i, 1, c) * 2 - 1) * spread * math.pi / 2
        d = 180 + 1330 * u ** 1.5
        s = 0.18 + smax * u ** 2.3
        sx = math.cos(tt * 9 + i) if flat else 1.0
        _put(out, sprs[(i + int(c)) % len(sprs)], 960 + side * math.cos(a) * d, cy + math.sin(a) * d * 0.8, s,
             side * rot * (u - 0.3) + 40 * (_rnd(seed, i, 2) - 0.5), sx=sx, al=min(1, u * 9))


def _confetti(t, n, cols, seed, vy=520.0, size=17, up=False):
    """紙ふぶき。up=True なら下から上へ（火の粉）。出だしは中心から吹き出す。"""
    pl = []
    e = _ease(t, 0.45)
    for i in range(n):
        v = vy * (0.7 + 0.7 * _rnd(seed, i))
        y = (_rnd(seed, i, 1) * (H + 80) + v * t) % (H + 80) - 40
        if up:
            y = H - y
        x = W * _rnd(seed, i, 2) + 45 * math.sin(t * (3 + 3 * _rnd(seed, i, 3)) + i)
        x, y = 960 + (x - 960) * e, 620 + (y - 620) * e
        a = t * (4 + 6 * _rnd(seed, i, 4)) + i
        s = size * (0.6 + 0.8 * _rnd(seed, i, 5))
        c, q, f = math.cos(a) * s, math.sin(a) * s, 0.25 + 0.75 * abs(math.cos(t * 8 + i * 1.3))
        pl.append(([(x + c, y + q), (x - q * f * 0.6, y + c * f * 0.6), (x - c, y - q), (x + q * f * 0.6, y - c * f * 0.6)],
                   cols[i % len(cols)]))
    return pl


def _spikes(cx, cy, r0, r1, n, rot, seed, wob=0.0, sy=0.78):
    """まんがの「ドン！」の形。"""
    pts = []
    for i in range(2 * n):
        a = TAU * i / (2 * n) + rot
        r = r0 if i % 2 else r1 * (0.84 + 0.3 * _rnd(seed, i)) * (1 + wob * math.sin(i * 2.4 + rot * 40))
        pts.append((cx + math.cos(a) * r, cy + math.sin(a) * r * sy))
    return pts


def _twinkle(out, t, col, n, seed, sc=0.9, hz=1.6):
    """キラッと光る大きめの星。消えるたびに場所が変わる。"""
    for i in range(n):
        c, u = divmod(t * hz * (0.8 + 0.5 * _rnd(seed, i)) + _rnd(seed, i, 1), 1)
        x, y = W * _rnd(seed, i, 2, c), 40 + 900 * _rnd(seed, i, 3, c)
        _put(out, s_star(col[i % len(col)]), x, y, sc * (0.5 + 0.7 * _rnd(seed, i, 4)) * math.sin(math.pi * u) * _ease(t, 0.2),
             90 * u)


# ---------------------------------------------------------------- 追加のシール絵
@lru_cache(None)
def s_bolt():
    p = Pen(220, 340)
    p.blob([[(18, -140), (-66, 22), (-8, 22), (-34, 140), (66, -30), (6, -30), (54, -140)]], "ffe45c", 3)
    return p.done(line="5a5a8c", lw=6, white=9)


@lru_cache(None)
def s_steam():
    """丸いもくもく（どの向きでも同じに見える湯気）。"""
    p = Pen(260, 260)
    p.blob([_ell(0, 0, 62, 62)] + [_ell(58 * math.cos(TAU * i / 7), 58 * math.sin(TAU * i / 7), 38, 38) for i in range(7)], "fff6ee", 3)
    p.line([(math.cos(q) * (8 + 7 * q), math.sin(q) * (8 + 7 * q)) for q in np.linspace(0, 6.5, 30)], "ffb59c", 9)
    return p.done(line="c4483a", lw=6, white=0, wcol=None)


@lru_cache(None)
def s_broken():
    """ひびの入った青いハート。"""
    p = Pen(300, 300)
    p.blob([_ell(-50, -22, 62, 60, -35), _ell(50, -22, 62, 60, 35),
            [(-60, -30), (60, -30)] + [(q * 109, 118 * (1 - abs(q) ** 1.55) ** 0.9) for q in np.linspace(1, -1, 41)]],
           "7d93cf", 6)
    p.shade("4d5f9e", -10, -12, 0.6)
    p.line([(4, -66), (-20, -26), (18, 4), (-14, 40), (8, 78)], "eef3ff", 11)
    p.ell(-62, -34, 15, 9, "dfe8ff", -40)
    return p.done(line="46507f", lw=6, white=8, wcol="e4eaf4")


@lru_cache(None)
def s_darkarm():
    """暗がりからのびてくるねこの手。"""
    p = Pen(360, 760)
    p.blob([[(-74, -120), (74, -120), (92, 372), (-92, 372)], _ell(0, -190, 118, 112)], "1a1030", 12)
    pad, toes = _paw_shapes()
    p.blob([e * 0.66 + (0, -166) for e in pad], "9a6fd0", 5)
    for e in toes:
        p.poly(e * 0.66 + (0, -176), "9a6fd0")
    return p.done(line="7a5cb8", lw=6, white=0, wcol=None)


@lru_cache(None)
def s_eyes(col):
    """顔は見えず、目だけ光っている。"""
    p = Pen(260, 130)
    for s in (-1, 1):
        p.poly(_ell(s * 56, 0, 40, 30, s * -14), col)
        p.ell(s * 56, 0, 8, 25, "150c28")
        p.ell(s * 56 - 13, -10, 7, 7, "ffffff")
    return p.done(line="150c28", lw=7, white=0, wcol=None)


# ---------------------------------------------------------------- 1. うれしい
PAWCOL = [("ff6fa3", "ffd0e1"), ("ffa030", "ffe3b5"), ("ffd22e", "fff4b5"), ("5fd070", "cdf5cb"),
          ("4db8f8", "caebff"), ("a883f2", "e4d5ff")]
PARTY = ("ff5f9b", "ffb02e", "fff04d", "5fdc78", "4dc3ff", "b18bff", "ffffff")


def fx_ureshii(t):
    r, a = _polar(960, 700)
    bt = _beat(t, 2.4)
    band = _smooth(-0.35, 0.35, np.cos(a * 9 + t * 5.0 + r / 900))
    hue = r / 1250 - t * 0.95 + a / TAU + 0.13 * band
    amp = 0.36 * _smooth(60, 620, r) + 0.06
    img = np.dstack([0.70 + amp * np.cos(TAU * (hue + ph)) for ph in (2 / 3, 1 / 3, 0)])
    glow = np.exp(-(r / (330 + 110 * bt)) ** 2) * 0.8
    pulse = np.exp(-((r - 1500 * ((t * 1.2) % 1)) / 90) ** 2) * 0.45      # 外へ走る光の輪
    img = _mix(img, (1, 1, 1), np.clip(band * 0.16 * _smooth(80, 500, r) + glow + pulse + max(0, 0.85 - t * 9), 0, 1))
    out = _upz(img, 1 + 0.5 * math.exp(-9 * t) + 0.05 * bt, cy=700)
    out = _polys(out, _confetti(t, 70, PARTY, 101, 560, 19))
    for i in range(18):                              # 奥：小さい肉球がビュンと上へ
        tt = t - _rnd(i, 2) * 0.5 + 0.05
        if tt < 0:
            continue
        per = 0.85 + _rnd(i, 1) * 0.5
        c, u = divmod(tt / per, 1)
        _put(out, s_paw(*PAWCOL[(i + int(c)) % 6]), 40 + 1840 * ((i * 0.618 + c * 0.37) % 1) + 34 * math.sin(tt * 7 + i),
             H + 70 - 1300 * u ** 0.75, 0.28 + 0.14 * _rnd(i, 3), 260 * u * (1 if i % 2 else -1), al=_clip01((1 - u) * 5))
    # 花火：大きい肉球が打ち上がって、小さい肉球と星にはじける
    small = [s_paw(*PAWCOL[k]) for k in range(6)]
    stars = [s_star(c) for c in ("fff27a", "ffffff", "ffb3d1")]
    for i, (x, y, t0) in enumerate(((290, 330, 0.0), (1630, 300, 0.10), (130, 640, 0.42), (1790, 620, 0.55),
                                    (520, 190, 0.80), (1400, 180, 0.95))):
        tt = t - t0 + 0.04
        if tt < 0:
            continue
        c, u = divmod(tt, 1.35)
        x += 130 * (_rnd(i, 13, c) - 0.5)
        up = 0.34
        if u < up:
            e = 1 - (1 - u / up) ** 2
            yy = H + 120 - (H + 120 - y) * e
            for j in range(1, 6):
                _put(out, stars[j % 3], x + 26 * math.sin(j * 2 + t * 20), yy + 75 * j, 0.62 - 0.08 * j, 60 * j)
            _put(out, small[(i + int(c)) % 6], x, yy, 0.85, 30 * math.sin(u * 30))
        else:
            v = u - up
            _burst(out, v, x, y, stars, 9, 330, 0.6, i * 7 + int(c), 0.75, 260)
            _burst(out, v, x, y, small, 9, 235, 0.42, i * 7 + 3 + int(c), 0.9, 420)
            if v < 0.16:
                _put(out, small[(i + int(c)) % 6], x, y, 0.9 + 4.5 * v, 0, al=1 - v / 0.16)
    # 噴水：下からポンポン（両端が高い）
    g = 3300.0
    for i in range(20):
        side = abs((i + 0.5) / 20 - 0.5) * 2
        v = math.sqrt(2 * g * (330 + 420 * side * (0.6 + 0.4 * _rnd(i, 4)) + 280 * _rnd(i, 5)))
        tt = t - (0.08 * _rnd(i, 6) if i % 2 == 0 else 0.14 + 0.4 * _rnd(i, 6)) + 0.05
        if tt < 0:
            continue
        c, u = divmod(tt, 2 * v / g + 0.1)
        x = 50 + 1820 * (i + 0.5) / 20 + 100 * (_rnd(i, 8, c) - 0.5) + 190 * (_rnd(i, 9, c) - 0.5) * u
        _put(out, small[(i * 5 + int(c) * 2) % 6], x, H + 120 - v * u + g * u * u / 2,
             (0.62 + 0.5 * _rnd(i, 10)) * (1 + 0.2 * math.exp(-u * 6)), (_rnd(i, 12) - 0.5) * 520 * u + 40 * (_rnd(i, 11) - 0.5))
    _twinkle(out, t, ("ffffff", "fff27a"), 12, 110, 1.0, 2.0)
    _fly(out, t, small, 5, 120, 1.1, 1.7)
    return _finish(out)


# ---------------------------------------------------------------- 2. びっくり
@lru_cache(None)
def _headmap(cx, cy, div=3):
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
    hit = math.exp(-((t % 0.8) * 6))                 # 0.8 秒ごとにもう一度ドン
    ph = d / 165 - (3.4 * (1 - math.exp(-8 * t)) + 2.3 * t)
    tri = np.abs((ph % 2) - 1)
    img = _mix(_c("ffcf1f"), _c("fff3a0"), _smooth(0.47, 0.53, tri))
    img = _mix(img, _c("ff7a2e"), (1 - _smooth(0.06, 0.09, np.abs(tri - 0.5))) * _smooth(150, 500, d))
    img = _mix(img, _c("ff9a2e"), _smooth(520, 1250, d) * 0.55)
    img = _mix(img, (1, 1, 1), np.full_like(d, max(0, 0.85 - t * 9)))
    sh = 26 * math.exp(-3 * t) + 13 * hit + 3
    jx, jy = sh * math.sin(t * 67), sh * math.cos(t * 81)
    out = _upz(img, 1.03 + 0.55 * math.exp(-9 * t) + 0.09 * hit, jx, jy, cy=660)
    k = int(t * 12)
    pl = []
    for i in range(38):                              # 集中線
        a = TAU * (i + 0.35 * _rnd(i, 21) + 0.25 * _rnd(i, k)) / 38
        ca, sa = math.cos(a), math.sin(a)
        rin = (690 + 190 * _rnd(i, 22, k)) * (1.6 - 0.6 * _ease(t, 0.18)) * (1 - 0.2 * abs(sa))
        w = 26 + 26 * _rnd(i, 23)
        n, u, o = np.array([-sa, ca]), np.array([ca, sa]), np.array([960, 620])
        tip = [o + u * (rin - 7 * math.cos(q)) + n * 7 * math.sin(q) for q in np.linspace(-1.5, 1.5, 6)]
        pl.append((tip + [o + u * 1400 + n * w, o + u * 1400 - n * w], ("19b6c4", "ff5a4d", "ffffff")[i % 3]))
    # 「ドン！」のトゲトゲ（ねこのうしろで大きさが弾む）
    e = _pop(t, 0.26, 3.2) * (1 + 0.13 * hit)
    wob = 0.05 * math.sin(t * 31)
    for r0, r1, col in ((452, 700, BROWN), (434, 668, "ff4f43"), (385, 580, "ffb01f"), (335, 490, "fffbe0")):
        pl.append((_spikes(960 + jx, 640 + jy, r0 * e, r1 * e, 17, 0.09 * math.sin(t * 5), 31, wob), col))
    out = _polys(out, pl)
    f1, f2 = s_fish(), s_fish("ff8a78", "ffe9dc")
    items = [(-690, -60, 1.3, 0), (715, -120, 1.35, 0), (-590, 330, .95, 1), (600, 320, 1.0, 1), (-810, -360, .9, 1),
             (820, 260, 1.05, 0), (-820, 250, 1.1, 0), (800, -390, .9, 1), (-480, -400, .7, 0), (490, -410, .7, 0)]
    for i, (dx, dy, sc, bell) in enumerate(items):
        tt = t - 0.012 * i
        e = _pop(tt, 0.3, 2.8)
        hop = abs(math.sin(t * 7.8 + i * 0.9))
        x = 960 + dx * e * (1 + 0.05 * hit) + 13 * math.sin(t * 58 + i * 2)
        y = 640 + dy * e - 75 * hop * _ease(tt - 0.25, 0.25)
        turn = 360 * _ease(((t + i * 0.17) % 1.3) - 0.75, 0.45) if i % 2 else 0
        rot = 26 * math.sin(t * 26 + i) if bell else 18 * math.sin(t * 15 + i) + turn
        _put(out, s_bell() if bell else (f1 if i % 4 else f2), x, y, sc * (0.4 + 0.6 * e) * (1.08 - 0.12 * hop), rot,
             sx=1 if bell or dx > 0 else -1)
    for q in range(4):
        _burst(out, t - 0.03 - 0.8 * q, 960, 620, [s_star("ffffff"), s_star("7ff0f5"), s_star("ff9a8a")], 18, 960, 0.8, 40 + q, 0.75, 200)
    _fly(out, t, [f1, s_bell(), f2], 6, 45, 0.95, 1.9, 300)
    return _finish(out)


# ---------------------------------------------------------------- 3. おこ
def _flame(t, base, hgt, n, seed, sway, grow):
    """ねこ耳みたいな三角が並ぶ炎の輪郭。両端ほど高い。"""
    pts = [(-20, H + 20)]
    wd = (W + 200) / n
    for i in range(n):
        x0 = -100 + i * wd
        side = min(1.0, abs(x0 + wd / 2 - 960) / 900)
        h = hgt * (0.40 + 0.85 * side ** 1.3) * (0.68 + 0.32 * math.sin(t * (17 + 8 * _rnd(seed, i)) + 6 * _rnd(seed, i, 1)))
        h *= 0.75 + 0.5 * _rnd(seed, i, 2) + 0.12 * math.sin(t * 5 + i)
        dx = sway * math.sin(t * 11 + i * 1.7 + seed)
        for u in np.linspace(0, 1, 23)[:-1]:
            v = abs(2 * u - 1)
            f = 0.62 * (1 - v ** 0.8) + 0.38 * (0.5 + 0.5 * math.cos(math.pi * v))
            pts.append((x0 + wd * u + dx * f * f * 1.6 + 20 * math.sin(f * 7 - t * 22 + i) * f, H - (base + h * f) * grow))
    pts.append((W + 20, H + 20))
    return pts


def _claw(x, y, ang, ln, w, p, q):
    """爪あと 1 本。p は伸び具合、q は後ろからの消え具合。"""
    u = np.linspace(q, max(p, q + 1e-3), 20)
    ca, sa = math.cos(ang), math.sin(ang)
    bow = 60 * np.sin(u * math.pi)
    cx, cy = x + ln * u * ca - bow * sa, y + ln * u * sa + bow * ca
    wd = w * np.sin(np.pi * np.clip((u - q) / max(p - q, 1e-3), 0, 1)) ** 0.7
    return np.concatenate([np.stack([cx - sa * wd, cy + ca * wd], 1), np.stack([cx + sa * wd, cy - ca * wd], 1)[::-1]])


def fx_oko(t):
    r, a = _polar(960, 700)
    bt = _beat(t, 2.5, 3.0)
    sh = 22 * math.exp(-2.5 * t) + 11 * bt + 3
    jx, jy = sh * math.sin(t * 71), sh * math.cos(t * 83)
    img = _mix(_c("ff7a2e"), _c("d3141f"), _smooth(150, 1000, r))
    img = _mix(img, _c("ff8a1f"), np.full_like(r, 0.38 * bt))
    img = _mix(img, _c("8c0a22"), _rays(a, 12, t * 3.2 + 0.12 * np.sin(r / 60 - t * 20), 0.3) * _smooth(220, 700, r) * (0.62 - 0.25 * bt))
    img = _mix(img, _c("ffe27a"), np.exp(-(r / (380 + 130 * bt)) ** 2) * 0.75)
    img = _mix(img, _c("fff0c8"), np.full_like(r, max(0, 0.8 - t * 9)))
    out = _upz(img, 1.03 + 0.5 * math.exp(-9 * t) + 0.06 * bt, jx, jy, cy=700)
    pl = []
    for k in range(3):                               # ギザギザの怒りオーラ
        e = _pop(t, 0.24, 2.6) * (1 + 0.10 * bt)
        r0, r1, col = ((590, 830, "8c0a22"), (550, 760, "ff3a24"), (470, 610, "ffcf4d"))[k]
        pl.append((_spikes(960 + jx, 680 + jy, r0 * e, r1 * e, 15, 0.12 * math.sin(t * 9), 33, 0.09 * math.sin(t * 37 + k)), col))
    gr = _pop(t, 0.24, 2.0) * (1 + 0.12 * bt)
    pl += [(_flame(t, 90, 700, 9, 1, 60, gr), "d81f1f"), (_flame(t + 3, 60, 540, 11, 2, 50, gr), "ff5a1f"),
           (_flame(t + 7, 40, 370, 13, 3, 40, gr), "ff9a1f"), (_flame(t + 5, 20, 220, 15, 5, 30, gr), "ffe04a")]
    pl += _confetti(t, 60, ("ffe04a", "ffb02e", "fff3b0", "ff7a2e"), 130, 1050, 15, up=True)
    n0 = int(t / 0.42)
    for k in (n0 - 1, n0):                           # 爪あとが左右交互に大きくガリッ
        tt = t - k * 0.42 - 0.02
        if k < 0 or not 0 <= tt < 0.62:
            continue
        p, q = _ease(tt, 0.11), _clip01((tt - 0.32) / 0.28) ** 1.5
        if q > 0.8:
            continue
        lf = k % 2 == 0
        yy = 40 + 230 * _rnd(k, 35)
        for j in range(3):
            for w, col in ((44, "6d0a1e"), (25, "fff3d6")):
                pl.append((_claw((520 - j * 165) if lf else (1400 + j * 165), yy + j * 25, math.radians(112 if lf else 68),
                                 860 - j * 60, w, p, q), col))
    out = _polys(out, pl)
    for s in (-1, 1):                                # 湯気がブシューッと横へ
        for j in range(6):
            tt = t - j * 0.075
            if tt < 0:
                continue
            u = (tt * 2.2) % 1
            e = 1 - (1 - u) ** 2
            _put(out, s_steam(), 960 + s * (270 + 600 * e), 560 - 150 * e + 26 * math.sin(j * 2.1), 0.22 + 0.72 * e, s * 200 * u + 50 * j,
                 al=_clip01((1 - u) * 2.2))
    for i, (x, y, sc) in enumerate(((230, 230, 1.5), (1690, 220, 1.6), (520, 130, .95), (1400, 125, 1.0), (110, 560, 1.05), (1810, 560, 1.1))):
        tt = t - 0.04 * i                            # 怒りマークが何度もボンッと出直す
        c, u = divmod(max(tt, 0), 0.82)
        e = _pop(u, 0.2, 4.0) * (1 - _ease(u - 0.70, 0.12) * 0.9) if tt > 0 else 0
        _put(out, s_anger(), x + jx * 1.5 + 90 * (_rnd(i, 36, c) - 0.5), y + jy * 1.5 + 70 * (_rnd(i, 37, c) - 0.5),
             sc * e * (1 + 0.10 * math.sin(t * 38 + i)), 22 * (_rnd(i, 38, c) - 0.5) + 7 * math.sin(t * 24 + i))
    g = 3400.0
    for i, (x, sc, hgt) in enumerate(((190, 1.15, 420), (1730, 1.15, 460), (440, .8, 330), (1490, .8, 300), (60, .75, 640), (1860, .75, 620))):
        v = math.sqrt(2 * g * hgt)                   # 火の玉がボンボン跳ねる
        tt = t - 0.05 * i + 0.05
        if tt < 0:
            continue
        c, u = divmod(tt, 2 * v / g + 0.03)
        _put(out, s_firecat(), x + (90 if x < 960 else -90) * (_rnd(i, 39, c) - 0.3), H + 60 - v * u + g * u * u / 2, sc,
             (v - g * u) * 0.012 * (1 if i % 2 else -1))
    _fly(out, t, [s_firecat(), s_anger()], 4, 140, 0.95, 1.7, 60)
    return _finish(out)


# ---------------------------------------------------------------- 4. がっかり
def _droop(t, base, amp, n, seed, grow):
    """上から垂れさがる、どんよりしたしずく形の影。左右ほど長い。"""
    x = np.linspace(-20, W + 20, 180)
    side = np.clip(np.abs(x - 960) / 940, 0, 1) ** 1.5
    y = np.full_like(x, base)
    for i in range(n):
        cx = (i + 0.2 + 0.6 * _rnd(seed, i)) * W / n
        ln = amp * (0.35 + 0.8 * _rnd(seed, i, 1)) * (1 + 0.28 * math.sin(t * (2.2 + 2 * _rnd(seed, i, 2)) + i * 2))
        w = W / n * (0.27 + 0.12 * _rnd(seed, i, 3))
        y = np.maximum(y, base + ln * np.sqrt(np.clip(1 - ((x - cx) / w) ** 2, 0, 1)) ** 0.8)
    y = cv2.GaussianBlur((y * (0.28 + 0.95 * side)).astype(np.float32)[None], (9, 1), 0)[0] * grow
    return np.concatenate([np.stack([x, y], 1), [(W + 20, -20), (-20, -20)]])


def fx_gakkari(t):
    x, y = _grid(4)
    r, a = _polar(960, 700)
    bt = _beat(t, 1.1, 2.5)
    img = _mix(_c("31427a"), _c("7f9bd0"), _smooth(0.1, 1.0, y / H))
    img = _mix(img, _c("22305f"), _rays(a, 7, np.log(r + 80) * 3 + t * 1.5, 0.9) * _smooth(250, 800, r) * 0.5)
    img = _mix(img, _c("141c40"), _smooth(520, 1250, r) * (0.62 + 0.16 * math.sin(t * 5)))
    sway = 70 * math.sin(t * 2.6)                    # ゆれるスポットライト
    hw = 90 + 0.52 * y
    cx = 960 + sway * (1 - y / 1000)
    beam = (1 - _smooth(hw * 0.75, hw * 1.12, np.abs(x - cx))) * _ease(t - 0.04, 0.2)
    img = _mix(img, _c("f3f0d0"), beam * (0.60 + 0.12 * bt))
    img = _mix(img, _c("fffbe0"), np.exp(-((x - 960) / 560) ** 2 - ((y - 1040) / 120) ** 2) * 0.55 * _ease(t, 0.2))
    fl = 0.0                                         # かみなり
    for t0 in (0.05, 1.15, 2.25):
        if 0 <= t - t0 < 0.5:
            fl = max(fl, math.exp(-(t - t0) * 9))
    img = _mix(img, _c("cfe0ff"), np.full_like(r, 0.55 * fl))
    out = _upz(img, 1 + 0.35 * math.exp(-9 * t), 14 * fl * math.sin(t * 70), 0, cy=700)
    pl = []
    for i in range(110):                             # 奥の雨すじ（ななめ）
        v = 2100 + 900 * _rnd(i, 46)
        yy = (_rnd(i, 47) * 1300 + v * t) % 1300 - 130
        xx = W * 1.1 * _rnd(i, 48) - 0.16 * yy
        ln, w = 75 + 80 * _rnd(i, 49), 2.5 + 3 * _rnd(i, 40)
        pl.append(([(xx, yy - ln), (xx + w, yy - ln), (xx - 0.16 * ln + w, yy), (xx - 0.16 * ln - w, yy)],
                   "bcd3ff" if i % 3 else "e9f2ff"))
    e = _pop(t, 0.4, 1.8)
    pl += [(_droop(t, 170, 420, 9, 50, e), "1b2550"), (_droop(t + 2, 90, 330, 11, 51, e), "2c3a72")]
    pl += [(_ell(960, 1140, 1250 * _ease(t, 0.35), 165), "6f8cc4"), (_ell(960, 1150, 1120 * _ease(t, 0.35), 135), "8fabdc")]
    out = _polys(out, pl)
    im = (out * 255).astype(np.uint8)
    drops = []
    for i in range(40):
        per = 0.62 + 0.35 * _rnd(i, 42)
        tt = t + 0.1 - 0.5 * _rnd(i, 43) * (i > 14)
        if tt < 0:
            continue
        c, u = divmod(tt / per, 1)
        px = 20 + 1880 * ((i * 0.618 + 0.29 * c) % 1)
        gy = 975 + 95 * _rnd(i, 44)
        if u < 0.62:
            f = u / 0.62
            drops.append((px - 90 * f, 60 + (gy - 60) * f ** 1.4, (0.4 + 0.55 * _rnd(i, 45)), 8))
        else:                                        # 水はねと波紋
            q = (u - 0.62) / 0.38
            px -= 90
            for s in (1, 0.55):
                cv2.ellipse(im, (int(px * 16), int(gy * 16)), (int((25 + 130 * q) * s * 16), int((7 + 30 * q) * s * 16)),
                            0, 0, 360, _c8("eaf3ff"), max(1, int(8 * (1 - q))), cv2.LINE_AA, 4)
            for s in (-1, -0.35, 0.4, 1):
                drops.append((px + s * 95 * q, gy - 120 * q * (1.5 - abs(s)) + 190 * q * q, 0.24 * (1 - q), s * 40))
    balls = ((60 + 330 * _ease(t, 1.8) + 40 * t, 1.05, 1), (1880 - 300 * _ease(t, 1.8) - 45 * t, 0.85, -1))
    for yx, sc, s in balls:                          # 毛糸玉がポテ、ポテと転がる
        xs = np.linspace(-20 if s > 0 else W + 20, yx, 50)
        ys = 1030 + 16 * np.sin(xs / 46 + t * 3) * np.clip(np.abs(yx - xs) / 90, 0, 1)
        pts = np.round(np.stack([xs, ys], 1) * 16).astype(np.int32)
        for col, w in (("2c3160", 19), ("b9bdf0", 10)):
            cv2.polylines(im, [pts], False, _c8(col), w, cv2.LINE_AA, 4)
    out = im.astype(np.float32) * (1 / 255)
    for i in range(7):                               # 割れたハートがくるくる落ちる
        per = 1.15 + 0.4 * _rnd(i, 55)
        tt = t - 0.13 * i + 0.1
        if tt < 0:
            continue
        c, u = divmod(tt / per, 1)
        px = (60 + 420 * _rnd(i, 56, c)) if (i + int(c)) % 2 else (1860 - 420 * _rnd(i, 56, c))
        _put(out, s_broken(), px + 40 * math.sin(tt * 5), -130 + 1330 * u ** 1.4, 0.55 + 0.45 * _rnd(i, 57), 50 * math.sin(tt * 4 + i) + 120 * u)
    for px, py, sc, rt in drops:
        _put(out, s_tear(), px, py, sc, rt)
    for (yx, sc, s) in balls:
        _put(out, s_yarn(), yx, 960 - 60 * abs(math.sin(t * 6 + s)), sc, yx * 1.5)
    for i, (cx, cy, sc) in enumerate(((265, 235, 1.3), (1655, 225, 1.35), (700, 60, .72), (1225, 55, .72))):
        e = _pop(t - 0.03 * i, 0.32, 3.0)
        sq = 0.07 * math.sin(t * 8 + i)              # 泣いてヒクヒクする
        if i < 2:
            for t0 in (0.05, 1.15, 2.25):
                u = t - t0 - 0.05 * i
                if 0 <= u < 0.42:
                    _put(out, s_bolt(), cx + (70 if i == 0 else -70), cy + 210 + 60 * _ease(u, 0.1), 1.25 * _pop(u, 0.12, 3), 12 * math.sin(u * 50),
                         al=_clip01((0.42 - u) * 8))
        _put(out, s_cloud(), cx + 32 * math.sin(t * 2.6 + i * 2), -320 + (cy + 320) * e + 22 * math.sin(t * 5.2 + i), sc * (1 + sq),
             5 * math.sin(t * 3.4 + i), sx=1 - 1.4 * sq)
    _fly(out, t, [s_tear()], 4, 150, 1.0, 1.7, 40, spread=0.5)
    return _finish(out)


# ---------------------------------------------------------------- 5. ひらめき
def _dashes(cx, cy, r0, r1, n, rot, col, w=11):
    """ピカピカ線（先の丸い短い棒を放射状に）。"""
    pl = []
    for i in range(n):
        an = TAU * i / n + rot
        d, m = np.array([math.cos(an), math.sin(an)]), np.array([-math.sin(an), math.cos(an)])
        r2 = r1 if i % 2 else r1 * 0.9
        for ww, c in ((w + 6, BROWN), (w, col)):
            pl.append(([np.array([cx, cy]) + d * (r0 - ww * math.cos(q)) + m * ww * math.sin(q) for q in np.linspace(-1.57, 1.57, 7)] +
                       [np.array([cx, cy]) + d * (r2 + ww * math.cos(q)) + m * ww * math.sin(q) for q in np.linspace(1.57, -1.57, 7)], c))
    return pl


def fx_hirameki(t):
    r, a = _polar(960, 620)
    on = _ease(t - 0.05, 0.22)
    bt = _beat(t, 2.4)
    lit = _mix(_c("12b3ee"), _c("ffe23a"), _rays(a, 11, -t * 7.0, 0.10))
    lit = _mix(lit, _c("ffffff"), _rays(a, 11, -t * 7.0 + 0.9, 0.10) * _rays(a, 22, t * 3, 0.3) * 0.35)
    lit = _mix(lit, _c("fffce0"), np.exp(-(r / (430 + 150 * bt)) ** 2) * 0.95)
    for k in range(2):                               # 光の輪が次々に広がる
        lit = _mix(lit, _c("ffffff"), np.exp(-((r - 1400 * ((t * 1.2 + k / 2) % 1)) / 46) ** 2) * 0.75)
    dark = _mix(_c("34479c"), _c("141c50"), _smooth(100, 1100, r))
    R = 1650 * on
    m = 1 - _smooth(R - 60, R + 1, r) if on > 0 else np.zeros_like(r)
    img = _mix(dark, lit, m)
    if 0 < on < 1:
        img = _mix(img, _c("fff27a"), np.exp(-((r - R) / 130) ** 2))
    out = _upz(img, 1 + 0.35 * math.exp(-7 * max(0, t - 0.05)) + 0.06 * bt, cy=620)
    g = _ease(t - 0.08, 0.2)
    pl = _confetti(max(0, t - 0.08), 60, ("ffffff", "ffe23a", "ff8fae", "7de8ff", "ffb02e"), 160, 480, 18) if g > 0 else []
    big = ((300, 440, 1.2, 0.03), (1620, 440, 1.2, 0.07))
    little = ((560, 170, .5, .22), (1370, 165, .5, .32), (110, 830, .62, .30), (1815, 820, .62, .42), (470, 860, .5, .55),
              (1460, 870, .5, .65), (90, 150, .5, .48), (1835, 150, .5, .58))
    for bx, by, sc, t0 in big:
        b = _pop(t - 0.13, 0.2, 3)
        if b > 0:
            pl += _dashes(bx, by - 22, 222 * b, (335 + 40 * math.sin(t * 15)) * b, 12, t * 1.6, "ffe23a", 13)
    out = _polys(out, pl)
    for s in (-1, 1):
        for i in range(8):                           # 足あとがタタタッと走る
            c, uu = divmod(max(0, t - 0.1), 1.2)
            u = i / 7
            tt = uu - 0.07 * i
            _put(out, s_paw(*PAWCOL[(i + int(c)) % 6]), 960 + s * (400 + 470 * u ** 0.8 + 16 * (1 if i % 2 else -1)),
                 1035 - 300 * u ** 1.6 + (32 if i % 2 else -32), 0.46 * _pop(tt, 0.14, 4) if t > 0.1 else 0, s * (70 - 55 * u),
                 al=_clip01((1.2 - uu) * 6))
    st = [s_star("fff27a"), s_star("ffffff"), s_star("ffb0c8")]
    for i, (bx, by, sc, t0) in enumerate(little):    # 小さい電球がポンポン出ては星にはじける
        tt = t - t0
        if tt < 0:
            continue
        c, u = divmod(tt, 1.05)
        x, y = bx + 60 * (_rnd(i, 58, c) - 0.5), by + 50 * (_rnd(i, 59, c) - 0.5)
        if u < 0.72:
            _put(out, s_bulb(), x, y, sc * _pop(u, 0.2, 3.6) * (1 + 0.08 * math.sin(t * 24)), 16 * math.sin(t * 13 + i))
        _burst(out, u, x, y, st, 7, 190, 0.38, i + 70, 0.5, 100)
        _burst(out, u - 0.70, x, y, st, 9, 230, 0.5, i + 80, 0.35, 100)
    for q in range(3):
        _burst(out, t - 0.07 - 1.0 * q, 960, 600, st, 22, 1050, 0.95, 90 + q, 0.85, 150)
    _twinkle(out, t, ("ffffff", "fff27a"), 10, 165, 1.0, 2.0)
    _fly(out, max(0, t - 0.08), st, 6, 170, 0.9, 2.1, 300)
    for i, (bx, by, sc, t0) in enumerate(big):
        e = _pop(t - t0, 0.24, 3.8)
        hop = abs(math.sin(t * 7.5 + i * 0.5))
        _put(out, s_bulb(), bx, by + 20 - 60 * hop, sc * e * (0.95 + 0.09 * hop), 16 * math.sin(t * 7.5 + i * 2), sx=1.06 - 0.10 * hop)
    return _finish(out)


# ---------------------------------------------------------------- 6. 大もうけ
def fx_oomouke(t):
    r, a = _polar(960, 760)
    bt = _beat(t, 2.4)
    img = _mix(_c("0fae62"), _c("03754a"), _smooth(200, 1200, r))
    img = _mix(img, _c("ffd22e"), _rays(a, 10, t * 6.0, 0.10) * (0.80 + 0.15 * bt) * _smooth(60, 500, r))
    img = _mix(img, _c("fff6b8"), np.exp(-(r / (440 + 170 * bt)) ** 2) * 0.95)
    img = _mix(img, _c("fff9d0"), np.exp(-((r - 1500 * ((t * 1.2) % 1)) / 60) ** 2) * 0.6)
    img = _mix(img, _c("fff6c8"), np.full_like(r, max(0, 0.85 - t * 9)))
    out = _upz(img, 1 + 0.5 * math.exp(-9 * t) + 0.05 * bt, cy=760)
    out = _polys(out, _confetti(t, 60, ("ffe25a", "fff6b8", "ffb81f", "ff6b5f", "ffffff"), 180, 620, 15))
    _twinkle(out, t, ("ffffff", "fff6a0"), 10, 185, 1.1, 2.0)
    for i in range(13):                              # お札の雨
        per = 1.15 + 0.5 * _rnd(i, 61)
        tt = t + per * (((i * 5) % 13 + 0.5) / 13)
        c, u = divmod(tt / per, 1)
        x = 60 + 1800 * ((i / 13 + c * 0.41 + 0.06 * _rnd(i, 60)) % 1)
        y = -170 + 1400 * u - 800 * (1 - _ease(t, 0.3))
        _put(out, s_note(), x + 80 * math.sin(tt * 4 + i), y, 0.62 + 0.36 * _rnd(i, 63), 38 * math.sin(tt * 7 + i * 1.7),
             sx=0.35 + 0.65 * abs(math.cos(tt * 5 + i)))
    g = 3300.0
    for i in range(30):                              # コインの大噴水
        s = -1 if i % 2 else 1
        v = math.sqrt(2 * g * (560 + 620 * _rnd(i, 64)))
        tt = t + 0.07 - (0.022 * i if i < 14 else 0.12 + 0.028 * i)
        if tt < 0:
            continue
        c, u = divmod(tt, 2 * v / g + 0.05)
        x = 960 + s * (560 + 250 * _rnd(i, 65, c)) + s * (680 * _rnd(i, 66, c) - 300) * u
        _put(out, s_coin(), x, H + 70 - v * u + g * u * u / 2, 0.5 + 0.38 * _rnd(i, 67), 30 * math.sin(tt * 5 + i),
             sx=math.cos(tt * (13 + 6 * _rnd(i, 68)) + i))
    for s in (-1, 1):                                # 招き猫の手（速いおいでおいで）
        e = _pop(t - 0.01, 0.3, 2.8)
        w = math.sin(t * 15 + (s > 0) * 1.5)
        _put(out, s_arm(), 960 + s * 620, H + 560 - (690 + 45 * abs(w)) * e, 1.08, s * (8 + 14 * w), anchor=(0, 300))
    e = _pop(t - 0.03, 0.34, 2.2) + 0.08 * min(t, 3) + 0.05 * bt
    for row in (2, 1, 0):                            # コインの山がドクドク跳ねる
        for i in range(15):
            x = 8 + i * 134 + (row % 2) * 67
            side = abs(x - 960) / 960
            y = H + 180 - (145 + 50 * side + 100 * row * (0.3 + 1.15 * side)) * e - 26 * abs(math.sin(t * 7.5 + i * 0.7 + row))
            if y < H + 65:
                _put(out, s_coin(), x, y, 0.7, (_rnd(i, row, 69) - 0.5) * 50 + 9 * math.sin(t * 9 + i))
    gl = [s_star("ffffff"), s_star("fff6a0")]
    for i in range(8):                               # 山のコインがキラッ
        c, u = divmod(t * 2.6 + i / 8, 1)
        sd = -1 if (i + int(c)) % 2 else 1
        _put(out, gl[i % 2], 960 + sd * (430 + 500 * _rnd(i, 70, c)), 760 + 260 * _rnd(i, 71, c), 1.0 * math.sin(math.pi * u) * _ease(t, .2), 100 * u)
    for q in range(3):
        _burst(out, t - 0.02 - 1.0 * q, 960, 640, [s_coin(), gl[0], gl[1]], 18, 1000, 0.62, 74 + q, 0.8, 300)
    _fly(out, t, [s_coin()], 6, 190, 0.95, 1.9, 60, flat=True)
    return _finish(out)


# ---------------------------------------------------------------- 7. ときめき
@lru_cache(None)
def _heartmap(cx, cy, div=3):
    x, y = _grid(div)
    th = np.linspace(0, TAU, 1500)
    hx = np.sin(th) ** 3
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
    _, a = _polar(960, 640, 3)
    u = (t * 1.25) % 1                               # ドクン、ドクン
    bt = math.exp(-u * 6) + 0.7 * math.exp(-((u - 0.3) % 1) * 7)
    ph = d / 190 - (2.4 * (1 - math.exp(-7 * t)) + 1.7 * t)
    tri = np.abs((ph % 2) - 1)
    img = _mix(_c("ff5fa2"), _c("ffb3d3"), _smooth(0.46, 0.54, tri))
    img = _mix(img, _c("a45cf0"), _smooth(450, 1350, d) * (0.6 + 0.15 * math.sin(t * 4)))
    img = _mix(img, _c("ffe0ee"), _rays(a, 12, t * 2.4, 0.25) * _smooth(150, 600, d) * 0.36)
    img = _mix(img, _c("fff4f4"), np.exp(-(d / (300 + 110 * bt)) ** 2) * 0.95)
    img = _mix(img, (1, 1, 1), np.full_like(d, max(0, 0.85 - t * 9)))
    out = _upz(img, 1 + 0.5 * math.exp(-9 * t) + 0.08 * bt)
    out = _polys(out, _confetti(t, 60, ("ffffff", "ffe08a", "ff8fc0", "d6a8ff", "ff5f8f"), 200, 430, 15))
    cols = (("ff3f7f", "ffb8cf"), ("ff7fb0", "ffdbe8"), ("b866f0", "ecd0ff"), ("ff6a5f", "ffd0c8"))
    small = [s_heart(*c, False) for c in cols]
    cats = [s_heart(*c) for c in cols]
    gl = [s_star("fff3a8"), s_star("ffffff")]
    for i in range(22):                              # 奥の小さいハートが立ちのぼる
        per = 1.1 + 0.6 * _rnd(i, 81)
        tt = t + 1.2 * _rnd(i, 82)
        c, v = divmod(tt / per, 1)
        _put(out, small[i % 4], 40 + 1840 * ((i * 0.618 + c * 0.31) % 1) + 50 * math.sin(tt * 4 + i), H + 80 - 1240 * v,
             (0.24 + 0.24 * _rnd(i, 83)) * _pop(t, 0.25) * (1 + 0.2 * bt), 28 * math.sin(tt * 5 + i))
    _twinkle(out, t, ("ffffff", "fff3a8"), 16, 205, 1.05, 1.9)
    for q in range(4):                               # 中心からハートがはじける
        _burst(out, t - 0.02 - 0.8 * q, 960, 620, small + gl, 24, 1020, 0.72, 86 + q, 0.8, 120, 120)
    spots = ((170, 720, 1.25), (1750, 700, 1.3), (330, 330, 1.0), (1590, 310, 1.0), (440, 900, .95), (1480, 920, .95),
             (110, 170, .75), (1810, 150, .75))
    for i, (x, y, sc) in enumerate(spots):
        e = _pop(t - 0.03 * i, 0.32, 3.2)
        c, v = divmod(t + 0.21 * i, 1.7)             # ときどきくるっと一回転
        turn = 360 * _ease(v - 1.2, 0.5) * (1 if x < 960 else -1)
        px = 960 + (x - 960) * e + 48 * math.sin(t * 4.2 + i * 1.4)
        _put(out, cats[i % 4], px, 660 + (y - 660) * e - 52 * abs(math.sin(t * 5.6 + i)), sc * (0.35 + 0.65 * e) * (1 + 0.17 * bt),
             18 * math.sin(t * 4.2 + i) + turn)
    _fly(out, t, [cats[0], small[1], cats[2], small[3]], 6, 210, 1.0, 1.7, 80)
    return _finish(out)


# ---------------------------------------------------------------- 8. ぜつぼう
def fx_zetsubou(t):
    r, a = _polar(960, 640)
    k = _ease(t, 0.25)
    bt = _beat(t, 2.0, 3.0)
    lr = np.log(r + 60)
    sw = _rays(a, 4, lr * 6.5 - t * 7.5, 0.35)       # 吸い込まれるうず
    sw2 = _rays(a, 7, lr * 9 - t * 11, 0.8)
    m = _smooth(180, 900, r)
    img = _mix(_c("8a4fe0"), _c("2b1066"), m)
    img = _mix(img, _c("0d0524"), sw * (0.35 + 0.5 * m))
    img = _mix(img, _c("d447c8"), sw2 * (1 - sw) * (0.22 + 0.35 * bt) * _smooth(200, 500, r))
    img = _mix(img, _c("05020f"), _smooth(1500 - 800 * k + 90 * bt, 2100 - 850 * k + 90 * bt, r) * 0.9)
    img = _mix(img, _c("cdb8ff"), np.exp(-(r / (370 + 70 * bt)) ** 2) * 0.72)
    if t < 0.1:
        img = _mix(img, (1, 1, 1), np.full_like(r, 0.8 * (1 - t / 0.1)))
    sh = 14 * math.exp(-3 * t) + 5 * bt
    out = _upz(img, 1.03 + 0.6 * math.exp(-7 * t) + 0.07 * bt, sh * math.sin(t * 63), sh * math.cos(t * 77))
    ey = [s_eyes(c) for c in ("ffe93b", "5ff5cf", "ff7fc0", "ff5a4d")]
    for i in range(26):                              # 奥：目だけがパチッ、パチッと波のように現れる
        ang = TAU * (i + 0.7 * _rnd(i, 93)) / 26
        d = 480 + 560 * _rnd(i, 94)
        x, y = 960 + math.cos(ang) * d * 1.05, 560 + math.sin(ang) * d * 0.62
        c, u = divmod(t * 1.25 - d / 1500 + 0.28, 1)
        if c < 0:
            continue
        op = min(1, u / 0.10) * (1 - _smooth(0.78, 0.9, u))
        if 0.42 < u < 0.52:
            op *= 0.12
        _put_squash(out, ey[(i + int(c)) % 4], x + 10 * math.sin(t * 9 + i), y, 0.34 + 0.4 * _rnd(i, 92), float(op))
    for i in range(6):                               # 人魂がぐるぐる
        s = -1 if i % 2 else 1
        an = t * 3.6 * s + i * 1.6
        e = _ease(t - 0.05, 0.3)
        _put(out, s_wisp(), 960 + s * (620 - 50 * (i // 2)) + 190 * math.sin(an), 430 + 210 * (i // 2) + 130 * math.cos(an * 1.3) + 300 * (1 - e),
             0.62 + 0.16 * (i % 3), 24 * math.sin(an * 1.7), sx=s, al=e)
    cats = ((180, 290, 1.25), (1740, 270, 1.3), (450, 140, .8), (1470, 130, .8), (130, 660, 1.1), (1790, 650, 1.1),
            (390, 520, .75), (1535, 510, .75))
    for i, (x, y, sc) in enumerate(cats):
        tt = t - 0.02 * i                            # 黒ねこが出たり引っこんだり
        c, u = divmod(max(0, tt), 1.15 + 0.1 * (i % 3))
        e = _pop(u, 0.18, 3.4) * (1 - _ease(u - 0.98, 0.14)) if tt > 0 else 0
        near = 1 + 0.22 * u
        _put(out, s_shadowcat(("ffe93b", "5ff5cf", "ff7fc0")[(i + int(c)) % 3], 0.5 < u < 0.58),
             x + (960 - x) * 0.09 * u + 9 * math.sin(t * 40 + i), y + 22 * math.sin(t * 6 + i), sc * e * near, 12 * math.sin(t * 5 + i * 2))
    for i, (x, y, rot, sc) in enumerate(((-60, 900, 68, 1.0), (1980, 880, -68, 1.0), (330, 1200, 14, .85), (1590, 1200, -14, .85),
                                         (-40, 420, 100, .7), (1960, 400, -100, .7))):
        c, u = divmod(t - 0.03 * i + 0.02, 0.95)     # 手がニュッとのびてつかもうとする
        if c < 0:
            continue
        e = _pop(u, 0.24, 2.4) * (1 - _ease(u - 0.62, 0.3))
        q = math.radians(rot)
        d = -330 + 460 * e
        _put(out, s_darkarm(), x + math.sin(q) * d * sc, y - math.cos(q) * d * sc, sc, rot + 9 * math.sin(t * 17 + i))
    _fly(out, t, [s_wisp(), s_shadowcat("ff5a4d")], 4, 220, 1.05, 1.7, 40)
    return _finish(out)


def _put_squash(out, mips, x, y, sc, op):
    """まぶたの開き具合 op で、たてにつぶして置く。"""
    if op > 0.03:
        _put(out, mips, x, y, sc * op, 0, sx=1 / max(op, 0.12))


EFFECTS = {
    "ureshii": (fx_ureshii, "虹色が回りながら光り、肉球が花火と噴水みたいに飛び出してはじける", "うれしい・やった"),
    "bikkuri": (fx_bikkuri, "ドン！のトゲトゲとねこ顔の波紋が何度も広がり、さかなと鈴が手前へ飛んでくる", "びっくり・ショック"),
    "oko": (fx_oko, "高く燃える炎、跳ね回る火の玉、大きな爪あと、何度もボンッと出る怒りマーク", "おこ・怒り"),
    "gakkari": (fx_gakkari, "どしゃ降りの涙とかみなり、垂れさがる影、割れたハート、さみしいスポットライト", "がっかり・かなしい"),
    "hirameki": (fx_hirameki, "パッと明るくなって光がぐるぐる回り、ねこ耳の電球と星が次々はじける", "ひらめき・なるほど"),
    "oomouke": (fx_oomouke, "コインの大噴水とお札の雨、金色の光、招き猫の手が速いおいでおいで", "大もうけ・お金"),
    "tokimeki": (fx_tokimeki, "ドクンドクンとハートの波紋が広がり、中心からハートと星がはじける", "うっとり・ときめき"),
    "zetsubou": (fx_zetsubou, "暗いうずに吸い込まれ、目が波のように光り、黒い手がニュッとのびてくる", "絶望・ゾッとする"),
}
