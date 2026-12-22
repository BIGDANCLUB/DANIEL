"""Procedural fire, airborne embers and distant wind-blown smoke."""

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


def sparks(w, h, seed, count):
    r = np.random.default_rng(seed)
    glints = np.zeros((h, w, 3), "f")
    for depth, n in enumerate([count, int(count * 0.13), int(count * 0.022)]):
        buf = np.zeros_like(glints)
        for i in range(n):
            x = int(r.uniform(0, w))
            y = int(h * r.uniform(0.04, 1) ** 0.83)
            size = r.uniform(0.25, 1.66) * [1.2, 2.4, 6.1][depth] * h / 1440
            length = size * r.uniform(0.7, 5.8)
            dx = int((x * 0.8 / w - 0.6 + r.normal() * 0.22) * length)
            p = r.uniform(0.25, 1.1)
            cv2.line(
                buf,
                (x, y),
                (x + dx, y - int(length)),
                (p, p * r.uniform(0.17, 0.64), p * 0.045),
                max(1, int(size)),
            )
        glints += blur(buf, [0.53, 1.65, 4.8][depth] * h / 1440) * [1, 0.86, 0.78][depth]
    return glints + blur(glints, 6 * h / 1440) * rgb(3.4, 1, 0.3)


def inferno(w, h):
    # Vary the lateral displacement with height to roll the flame fronts.
    x, y = grid(w, h)
    u = x * 1.78
    a = turbulence(u * 3.2, y * 3.2, 119)
    b = turbulence(u * 3.3, y * 3.3, 442)
    xx = u + 0.054 * a + 0.066 * (1 - y)
    yy = y + 0.045 * b
    curls = turbulence(xx * 6, yy * 3.1, 9, 7, 0.58)
    tongues = turbulence(12 * xx + 0.26 * curls, 4 * yy + 0.25 * curls, 801, 6, 0.56)
    thin = turbulence(29 * xx + 0.34 * curls, 15 * yy + 0.36 * tongues, 17, 5)
    ridge = np.abs(0.41 * curls + 0.48 * tongues + 0.14 * thin)
    flank = 0.26 * np.exp(-(((x - 0.64) / 0.145) ** 2)) - 0.18 * np.exp(
        -(((x - 0.31) / 0.245) ** 2)
    )
    heat = 1.66 * (y - 0.48 - flank) + 0.16 * curls + 0.21 * tongues + 0.047 * thin + 0.085 * a
    # Layer hot rims over wider amber tongues, keeping black smoke between.
    heat += 0.21 * np.exp(-ridge * 6) + 0.08 * np.sin(7 * ridge)
    scale = np.array([-0.44, -0.16, -0.055, 0.06, 0.19, 0.39, 0.61, 0.93, 1.5])
    colors = (
        np.array(
            [
                [8, 13, 22],
                [28, 23, 28],
                [77, 26, 12],
                [154, 35, 8],
                [227, 67, 9],
                [255, 127, 17],
                [255, 188, 50],
                [255, 240, 148],
                [255, 255, 238],
            ],
            dtype="f",
        )
        / 255
    )
    light = np.stack([np.interp(heat, scale, c).astype("f") for c in colors.T], axis=2)
    smoke = turbulence(u * 4 + 0.37 * b, y * 4 + 0.32 * a, 423, 8, 0.58)
    soot = smooth(0.06, 0.67, 0.42 * smoke + 0.13 * a + 0.31 - 1.55 * (y - 0.24))
    underside = sat(0.38 - 0.38 * smoke + 0.12 * b)
    ambient = rgb(0.016, 0.032, 0.058) + rgb(0.13, 0.16, 0.19) * underside[..., None]
    ambient += (
        rgb(0.47, 0.093, 0.012)
        * (sat(0.19 + 1.7 * y - 0.21 * smoke) * smooth(0.12, 0.66, y))[..., None]
    )
    light += soot[..., None] * (ambient - light)
    light += blur(light, 58 * h / 1440) * rgb(0.24, 0.16, 0.075)
    light *= 1 - 0.58 * smooth(0.74, 1.05, y)[..., None]
    light *= 1 - 0.26 * ((x - 0.46) ** 2 + (y - 0.54) ** 2)[..., None]
    return sat(blur(light, 0.98 * h / 1440) + sparks(w, h, 610, 1030))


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
