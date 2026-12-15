"""机上の試作機と蝶ネクタイで共用する電子部品。原点は各部品の底面。"""

from math import cos, pi, sin, tau

import stage as S
from kit import empty

from bench import ball, box, cyl, ring, screw, text, wire

# 基板上の位置、試作時の位置、試作時の拡大率
layout = {
    "mic": ((-3.18, 0.34), (-4, 0), 2.25),
    "speaker": ((2.88, 0), (3.85, 0.4), 1.94),
    "chip": ((-0.81, 0.45), (-0.04, 0.4), 2.45),
    "dial": ((-1.99, 0.08), (-2.17, -2.33), 1.69),
    "memory": ((-0.79, -0.52), (0.5, -2.34), 2.07),
    "amp": ((1.45, 0.54), (2.89, -2.27), 1.68),
    "cell": ((0.27, 0), (0.28, 3.05), 1.78),
    "filter": ((-3.19, -0.67), (-2.51, 2.75), 1.69),
    "direct": ((-3.18, 0.34), (-4, 0), 2.25),
    "switch": ((1.49, -0.48), (1.49, -0.48), 1),
}


def pcb(p, w, d, mask="oxide", h=0.12):
    box(p, (0, 0, h / 2), (w, d, h), mask, min(0.05, h * 0.36))
    box(p, (0, 0, h * 0.5), (w + 0.003, d + 0.003, 0.014), "brass", 0.006)
    for k in (-1, 1):
        for j in (-1, 1):
            x, y = k * (w * 0.5 - 0.097), j * (d * 0.5 - 0.097)
            cyl(p, (x, y, h), 0.059, 0.006, "gold", n=16)
            cyl(p, (x, y, h + 0.006), 0.029, 0.004, "mask", n=16)


def board(p):
    pcb(p, 7.64, 2.38, "petrol", 0.16)
    for j in (-1, 1):
        for i in range(26):
            x = (i - 12.5) * 0.254
            box(p, (x, 1.11 * j, 0.164), (0.146, 0.095, 0.013), "gold", 0.006)
            if i % 3 == 0:
                cyl(p, (x, 1.11 * j, 0.171), 0.029, 0.005, "mask", n=10)
        for i in range(9):
            y = j * (1.03 - i * 0.087)
            x = -2.8 + i * 0.21
            wire(
                p,
                [
                    (x - 1, j * 0.15, 0.16),
                    (x, y, 0.16),
                    (1.07 + i * 0.15, y, 0.16),
                    (2.5 + i * 0.11, 0.04 * j, 0.16),
                ],
                0.011,
                "oxide",
            )
        for k in (-1, 1):
            screw(p, k * 3.58, j * 0.95, 0.163, 0.11)
    for x in (-1.21, -0.36, 0.86, 1.05, 1.94):
        for j in range(4):
            smd(p, x, -0.88 + j * 0.52, 0.17, 0.71)
    text(p, (0.16, -0.885, 0.17), "V O X   /   0 8", 0.135)


def smd(p, x, y, z, k=1):
    box(p, (x, y, z + 0.04 * k), (0.125 * k, 0.25 * k, 0.08 * k), "nickel", 0.012)
    box(p, (x, y, z + 0.05 * k), (0.13 * k, 0.14 * k, 0.09 * k), "rubber", 0.01)


def ic(p, memory=False):
    w, d, n = (0.45, 0.72, 5) if memory else (0.59, 0.68, 6)
    for j in (-1, 1):
        for i in range(n):
            y = d * ((i + 0.5) / n - 0.5)
            x = j * w * 0.48
            wire(
                p,
                [(x, y, 0.125), (x + j * 0.066, y, 0.11), (x + j * 0.09, y, 0.033), (x + j * 0.14, y, 0.023)],
                0.026,
                "nickel",
            )
            box(p, (x + j * 0.135, y, 0.018), (0.073, 0.063, 0.035), "tin", 0.01)
    box(p, (0, 0, 0.124), (w, d, 0.204), "abs", 0.041)
    cyl(p, (-w * 0.33, d * 0.335, 0.226), 0.032, 0.004, "graphite")
    text(p, (0, 0.049, 0.228), "M24" if memory else "VX-8", 0.145, "piping")
    text(p, (0, -0.098, 0.228), "EEPROM" if memory else "P I T C H", 0.081, "tin")
    if memory:
        for i in range(4):
            box(p, (-0.132 + i * 0.088, -0.23, 0.228), (0.05, 0.041, 0.009), "ice", 0.004)


def transducer(p, kind):
    if kind == "speaker":
        cyl(p, (0, 0, 0), 0.76, 0.22, "graphite", 0.86, n=64)
        cyl(p, (0, 0, 0.22), 0.866, 0.072, "nickel", n=64)
        cyl(p, (0, 0, 0.292), 0.83, 0.022, "onyx", n=64)
        ring(p, (0, 0, 0.32), 0.779, 0.041, "graphite")
        ring(p, (0, 0, 0.338), 0.69, 0.074, "rubber")
        S.grid(
            p,
            [
                [(r * cos(i * tau / 64), r * sin(i * tau / 64), z) for i in range(64)]
                for r, z in ((0.14, 0.32), (0.29, 0.328), (0.44, 0.343), (0.59, 0.39), (0.64, 0.37))
            ],
            "graphite",
            True,
        )
        for r in (0.44, 0.49, 0.54):
            ring(p, (0, 0, 0.347 + (r - 0.44) * 0.3), r, 0.009, "abs")
        ball(p, (0, 0, 0.331), (0.312, 0.312, 0.136), "abs", n=40)
        ring(p, (0, 0, 0.347), 0.322, 0.015, "copper")
        for i in range(4):
            a = pi / 4 + i * pi / 2
            screw(p, 0.792 * cos(a), 0.792 * sin(a), 0.346, 0.052)
        return
    if kind == "direct":
        box(p, (0, -0.27, 0.102), (0.51, 0.47, 0.204), "graphite", 0.042)
        p = empty((0, -0.659, 0.258), p)
        p.rotation_euler.x = -pi / 2
        cyl(p, (0, 0, 0), 0.198, 1.54, "graphite")
        for z in (0.02, 0.22, 1.33, 1.47):
            cyl(p, (0, 0, z), 0.214, 0.058, "brass" if z == 1.33 else "nickel")
        for i in range(10):
            z = 0.366 + i * 0.09
            for a in range(6):
                b = a * tau / 6
                box(p, (0.192 * cos(b), 0.192 * sin(b), z), (0.018, 0.133, 0.046), "onyx", 0.008, (0, 0, b))
        cyl(p, (0, 0, 1.54), 0.188, 0.037, "abs")
        ring(p, (0, 0, 1.57), 0.18, 0.02, "nickel")
        return
    cyl(p, (0, 0, 0), 0.378, 0.49, "nickel", n=56)
    for z in (0.06, 0.41):
        ring(p, (0, 0, z), 0.376, 0.011, "graphite")
    cyl(p, (0, 0, 0.49), 0.313, 0.008, "abs", n=48)
    ring(p, (0, 0, 0.49), 0.34, 0.028, "tin")
    for j in range(-7, 8):
        x = j * 0.041
        y = (0.31**2 - x * x) ** 0.5
        for k in (0, 1):
            wire(p, [((x, u) if k else (u, x)) + (0.502 + 0.006 * k,) for u in (-y, y)], 0.006, "tin")
    for i in (-1, 1):
        box(p, (0.16 * i, -0.357, 0.059), (0.092, 0.24, 0.09), "brass", 0.017)


def dial(p):
    cyl(p, (0, 0, 0), 0.66, 0.435, "graphite", n=64)
    cyl(p, (0, 0, 0.435), 0.74, 0.073, "brass", n=64)
    cyl(p, (0, 0, 0.508), 0.705, 0.023, "abs", n=64)
    for i in range(41):
        a = (i - 20) * 0.123
        major = i % 5 == 0
        r = 0.61 if major else 0.647
        box(
            p,
            (r * sin(a), r * cos(a), 0.535),
            (0.024 if major else 0.013, 0.126 if major else 0.061, 0.009),
            "orange" if i == 20 else "cream",
            0.003,
            (0, 0, -a),
        )
    text(p, (0, -0.611, 0.538), "F R Q", 0.099, "cream")
    knob = empty((0, 0, 0.54), p)
    cyl(knob, (0, 0, 0), 0.47, 0.248, "graphite", n=64)
    for i in range(44):
        a = i * tau / 44
        cyl(knob, (0.461 * cos(a), 0.461 * sin(a), 0.006), 0.023, 0.228, "tin", n=8)
    cyl(knob, (0, 0, 0.248), 0.469, 0.053, "nickel", 0.434, n=64)
    cyl(knob, (0, 0, 0.301), 0.405, 0.012, "petrol", n=64)
    ring(knob, (0, 0, 0.316), 0.37, 0.009, "brass")
    box(knob, (0, 0.239, 0.321), (0.074, 0.385, 0.027), "orange", 0.013)
    cyl(knob, (0, 0, 0.314), 0.077, 0.024, "brass")
    knob.rotation_euler.z = -0.88
    return knob


def cell(p):
    cyl(p, (0, 0, 0), 0.723, 0.09, "abs", n=64)
    cyl(p, (0, 0, 0.09), 0.682, 0.242, "nickel", n=64)
    ring(p, (0, 0, 0.325), 0.642, 0.044, "tin")
    cyl(p, (0, 0, 0.33), 0.612, 0.033, "nickel", 0.576, n=64)
    ring(p, (0, 0, 0.365), 0.516, 0.009, "tin")
    for x in (-0.66, 0.66):
        box(p, (x, 0, 0.195), (0.12, 0.31, 0.39), "graphite", 0.022)
        box(p, (x * 0.91, 0, 0.383), (0.245, 0.31, 0.045), "brass", 0.015)
    for y, label, size in [(0.262, "+", 0.29), (0, "CR1220", 0.183), (-0.21, "LITHIUM  3V", 0.097)]:
        text(p, (0, y, 0.367), label, size, "graphite")


def module(p, amp):
    pcb(p, 1.034, 0.84, "oxide" if amp else "cobalt")
    q = empty((-0.176, 0, 0.127), p)
    q.scale = (0.56,) * 3
    ic(q)
    if amp:
        for y in (-0.193, 0.193):
            cyl(p, (0.213, y, 0.12), 0.162, 0.384, "cobalt")
            cyl(p, (0.213, y, 0.504), 0.145, 0.023, "nickel")
            ring(p, (0.213, y, 0.156), 0.163, 0.009, "nickel")
            text(p, (0.213, y, 0.53), "+", 0.242, "tin")
    else:
        for y in (-0.176, 0.176):
            cyl(p, (0.221, y, 0.12), 0.133, 0.127, "graphite")
            for i in range(9):
                a = i * tau / 9
                ring(p, (0.22 + 0.094 * cos(a), y + 0.094 * sin(a), 0.233), 0.041, 0.02, "copper")
        text(p, (-0.111, 0.304, 0.126), "FB - 01", 0.116)
    for x in (-0.434, 0.436):
        for y in (-0.176, 0, 0.176):
            smd(p, x, y, 0.123, 0.56)


def switch(p):
    box(p, (0, 0, 0.24), (1.028, 0.544, 0.48), "graphite", 0.048)
    box(p, (0, 0, 0.48), (1.053, 0.567, 0.071), "nickel", 0.031)
    box(p, (0, 0, 0.52), (0.879, 0.387, 0.038), "onyx", 0.015)
    slider = empty((-0.232, 0, 0.54), p)
    box(slider, (0, 0, 0.073), (0.358, 0.34, 0.146), "orange", 0.032)
    for i in range(-2, 3):
        box(slider, (i * 0.058, 0, 0.15), (0.023, 0.295, 0.029), "brass", 0.009)
    text(p, (-0.23, 0, 0.545), "ON", 0.16, "ice")
    text(p, (0.23, 0, 0.545), "OFF", 0.15, "cream")
    return slider


def power(p):
    box(p, (0, 0, 1.27), (6, 3.4, 2.54), "graphite", 0.24)
    box(p, (0, 0, 2.532), (5.6, 2.9, 0.108), "tin", 0.052)
    box(p, (-0.83, 0.15, 2.6), (3.17, 1.36, 0.105), "onyx", 0.05)
    text(p, (-0.83, 0.15, 2.66), "03.0 V", 0.77, "ice")
    for y in (-0.63, 0.63):
        cyl(p, (1.69, y, 2.59), 0.481, 0.39, "abs")
        cyl(p, (1.69, y, 2.98), 0.431, 0.04, "nickel")
    for x, m in [(-1, "cord"), (1, "abs")]:
        cyl(p, (x, -1.72, 1.29), 0.28, 0.48, m, r=(pi / 2, 0, 0))
        wire(
            p,
            [
                (x, -2.2, 1.29),
                (x, -2.63, 0.48),
                (x * 1.2, -3, 0.1),
                (x * 1.42, -4.82, 0.076),
                (x * 0.49, -5.54, 0.19),
            ],
            0.079,
            m,
        )


def make(key, p):
    if key in ("mic", "speaker", "direct"):
        transducer(p, key)
    elif key in ("chip", "memory"):
        ic(p, key == "memory")
    elif key in ("filter", "amp"):
        module(p, key == "amp")
    else:
        return {"cell": cell, "dial": dial, "switch": switch}[key](p)
