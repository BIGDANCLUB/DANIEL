"""感情が大きく動く場面の背景エフェクト（横 1920x1080 / 30fps）。12/26 ユーザー決定：残すのは「うれしい（肉球）」と、ニャースインフォをまねて作り直した「怒り（黒い地に炎）」の2つだけ。ほかの6つはやめた。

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


# ---------------------------------------------------------------- 背景の下地
@lru_cache(None)
def _polar(cx, cy, div=4):
    x, y = _grid(div)
    return np.hypot(x - cx, y - cy), np.arctan2(y - cy, x - cx)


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


# ---------------------------------------------------------------- 3. おこ


def _noise_tex(seed, n=512, sig=8.0):
    """上下左右がつながる、なめらかな乱数の模様（0..1）。"""
    rs = np.random.RandomState(seed)
    a = rs.rand(n, n).astype(np.float32)
    a = cv2.GaussianBlur(np.tile(a, (3, 3)), (0, 0), sig)[n:2 * n, n:2 * n]
    a = (a - a.min()) / (a.max() - a.min())
    return np.ascontiguousarray(a)


_FIRE = {}


def _fire_parts():
    if not _FIRE:
        w, h = W // 2, H // 2
        _FIRE["tex"] = [_noise_tex(11, sig=14), _noise_tex(12, sig=6), _noise_tex(13, sig=2.5), _noise_tex(14, sig=22)]
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        _FIRE["xy"] = (xx, yy)
        # 色のはしご：黒 → 暗い赤 → オレンジ → 黄色 → 白（BGR）
        st = np.array([0.0, 0.16, 0.34, 0.52, 0.70, 0.86, 1.0], np.float32)
        cols = np.array([(0, 0, 0), (0, 8, 70), (0, 60, 205), (10, 140, 255), (70, 215, 255), (200, 248, 255), (255, 255, 255)], np.float32) / 255
        x = np.linspace(0, 1, 1024, dtype=np.float32)
        _FIRE["lut"] = np.stack([np.interp(x, st, cols[:, c]) for c in range(3)], 1).astype(np.float32)
    return _FIRE


def _samp(tex, x, y):
    n = tex.shape[0]
    return cv2.remap(tex, np.mod(x, n).astype(np.float32), np.mod(y, n).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)


def fx_oko(t):
    """怒り（12/26 ユーザー指定：ニャースインフォの怒りの画面をまねる）。
    黒い地に、下から本物っぽい炎が燃え上がる。下は白く、まん中は黄色〜オレンジ、上は暗い赤の炎の先と火の粉、いちばん上は黒。
    猫・名札・字幕（赤い筆文字に白ふち＋黒ふち）は kaisetsu.py の側で、いつもの2匹並びのまま上に重ねる。"""
    f = _fire_parts()
    xx, yy = f["xy"]
    h, w = xx.shape
    t1, t2, t3, t4 = f["tex"]
    yn = (h - 1 - yy) / h                                    # 0＝いちばん下、1＝いちばん上
    wx = (_samp(t4, xx * 0.9, yy * 0.9 + t * 150) - 0.5) * 70 * (0.3 + yn)   # 炎が左右にゆらぐ
    a = _samp(t1, (xx + wx) * 0.75, yy * 0.30 + t * 250)     # 大きな炎のかたまり（たてに長い）
    b = _samp(t2, (xx + wx) * 1.5, yy * 0.55 + t * 420)      # 炎の舌
    c = _samp(t3, (xx + wx * 0.6) * 2.6, yy * 1.0 + t * 620)  # 細かいすじ
    n = 0.50 * a + 0.32 * b + 0.18 * c
    col = _samp(t1, xx * 0.55 + 40 * t, np.full_like(xx, 77.0) + t * 60)     # 場所ごとの炎の高さ
    top = 0.50 + 0.34 * col                                  # 炎の先の高さ
    grow = 0.35 + 0.65 * _ease(t, 0.25)                      # 出だしは下からボッと立ち上がる
    heat = (1.0 - yn / (top * grow)) * 1.15 + (n - 0.5) * 1.55
    heat = heat + 0.75 * np.clip(1 - yn / 0.16, 0, 1)         # いちばん下は白く
    hole = np.clip((0.6 * b + 0.4 * c - 0.60) * 5, 0, 1) * np.clip(yn * 2.2, 0, 1)   # 炎のすき間（暗いすじ）
    heat = np.clip(heat - hole * 0.45, 0, 1) ** 1.25
    img = f["lut"][np.clip(heat * 1023, 0, 1023).astype(np.int32)]
    out = cv2.resize(img, (W, H), interpolation=cv2.INTER_CUBIC)
    np.clip(out, 0, 1, out=out)
    for i in range(46):                                      # 火の粉
        sp = 0.28 + 0.5 * _rnd(i, 71)
        u = (t * sp + _rnd(i, 72)) % 1
        x = W * _rnd(i, 73) + 60 * math.sin(t * 2.3 + i)
        y = H * (0.70 - 0.72 * u)
        r = 2 + 4 * _rnd(i, 74)
        al = (1 - u) ** 1.5
        cv2.circle(out, (int(x), int(y)), int(r), (0.10 * al, 0.55 * al, 1.0 * al), -1, cv2.LINE_AA)
    return out


EFFECTS = {
    "ureshii": (fx_ureshii, "虹色が回りながら光り、肉球が花火と噴水みたいに飛び出してはじける", "うれしい・やった"),
    "oko": (fx_oko, "ニャースインフォの怒りの画面をまねた形：黒い地に、下から炎が燃え上がる（下は白、まん中は黄色〜オレンジ、上は火の粉）", "おこ・怒り"),
}
