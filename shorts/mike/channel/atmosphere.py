"""Distant wind-blown smoke above the porch."""

import cv2
import numpy as np

cv2.setNumThreads(1)


def sat(a):
    return np.clip(a, 0, 1)


def smooth(a, b, x):
    t = sat((x - a) / (b - a))
    return t * t * (3 - 2 * t)


def rgb(*v):
    return np.array(v, dtype="f")


def grid(w, h):
    y, x = np.mgrid[0:h, 0:w].astype("f")
    return x / w, y / h


def turbulence(x, y, seed, octaves=6, gain=0.54):
    rng = np.random.default_rng(seed)
    data = rng.standard_normal((512, 512), dtype="f")
    a = 0
    for j in range(octaves):
        a = a + gain**j * cv2.remap(
            data, x + 17 * j, y + 33 * j, cv2.INTER_CUBIC, borderMode=cv2.BORDER_WRAP
        )
        x, y = 1.64 * x + 1.19 * y, 1.64 * y - 1.19 * x
    return a


def blur(a, r):
    if r > 6:
        h, w = a.shape[:2]
        s = max(2, int(r / 3))
        little = cv2.resize(a, (w // s, h // s), interpolation=cv2.INTER_AREA)
        return cv2.resize(blur(little, r / s), (w, h), interpolation=cv2.INTER_CUBIC)
    return cv2.GaussianBlur(a, (0, 0), r)


def smoke_trail(image):
    h, w = image.shape[:2]
    x, y = grid(w, h)
    # Prevailing wind blows from the roof line to the left.
    noise = turbulence(13 * x, 9 * y, 740)
    eddy = turbulence(30 * x + 0.43 * noise, 22 * y + 0.4 * noise, 46)
    t = sat((0.45 - x) / 0.45)
    centre = 0.34 - 0.27 * np.sqrt(t) + 0.023 * np.sin(9 * t)
    width = 0.013 + 0.072 * t
    density = 1.05 - abs((y - centre) / width + 0.32 * noise) + 0.23 * eddy
    sky = smooth(0.42, 0.28, y) * smooth(0.455, 0.399, x)
    mask = blur(sat(density) * sky * (0.88 - t * 0.39), 4 * w / 2560)
    tint = (
        rgb(0.082, 0.094, 0.162)
        + rgb(0.16, 0.122, 0.115) * sat(0.38 + 0.22 * eddy + 0.23 * noise)[..., None]
    )
    return image + (tint - image) * mask[..., None]
