"""Camera punch for the cold opens: zoom, streak and jolt the finished picture on every hit."""

import math
import cv2
import numpy as np
from math import sin, cos


def punch(a, t, hits, cuts=(), calm=1.0):
    """Zoom, streak and jolt the finished picture. hits: (time, strength); cuts: soft pushes on a cut."""
    h, w = a.shape[:2]
    k = max([s * math.exp(-(t - at) * 9) for at, s in hits if 0 <= t - at < 0.6] + [0])
    k *= calm
    c = calm * max([0.55 * math.exp(-(t - at) * 14) for at in cuts if 0 <= t - at < 0.3] + [0])
    z = 1 + 0.10 * k + 0.07 * c
    if z < 1.004:
        return a
    dx, dy, r = 20 * k * sin(t * 83), 26 * k * cos(t * 97), 1.6 * k * sin(t * 71)
    M = lambda s: cv2.getRotationMatrix2D((w / 2, h * 0.46), r, s) + np.array([[0, 0, dx], [0, 0, dy]])
    warp = lambda s: cv2.warpAffine(a, M(s), (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    sharp = warp(z)
    streak = sum(warp(z * (1 + 0.012 * j * max(k, c))) for j in range(1, 9)) / 8
    yy, xx = np.mgrid[-1 : 1 : h * 1j, -1 : 1 : w * 1j].astype("f")
    edge = np.clip((np.sqrt(xx**2 + (yy + 0.08) ** 2) - 0.35) / 0.5, 0, 1)[..., None]  # faces stay clear
    b = sharp + (streak - sharp) * edge
    return b * (1 + 0.22 * k)
