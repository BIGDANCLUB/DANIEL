"""3D の発音点・受音点をカメラに投影し、光の波と残光を重ねる。"""

from math import cos, pi, sin, tau

import cv2
import numpy as np
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

CYAN = (58, 226, 255)
GOLD = (255, 181, 44)
RED = (255, 48, 22)
MINT = (47, 255, 152)
VIOLET = (190, 96, 255)
PINK = (255, 68, 135)
U = np.linspace(0, 1, 161)


def clip(t):
    return max(0, min(1, t))


def sound(name, items, keys, at):
    def overlay(path, sc, t):
        src = cv2.imread(path)
        h, w = src.shape[:2]
        k = w / 540
        layer = np.zeros_like(src)

        def point(key, z, x=0, y=0):
            v = world_to_camera_view(sc, sc.camera, items[key].matrix_world @ Vector((x, y, z)))
            return np.array([540 * v.x, 960 * (1 - v.y)])

        def stroke(pts, color, width=3, opacity=1):
            if opacity <= 0:
                return
            cv2.polylines(
                layer,
                [np.rint(np.asarray(pts) * k * 16).astype("int32")],
                False,
                tuple(c * opacity for c in color[::-1]),
                max(1, round(width * k)),
                cv2.LINE_AA,
                shift=4,
            )

        def beam(pts, color, opacity=1, width=3):
            stroke(pts, color, width + 2, opacity * 0.93)
            stroke(pts, tuple(51 + 0.8 * c for c in color), width, opacity)

        def pulse(center, r, a, color, alpha, wave=0, cycles=5):
            phase = tau * U
            radius = r * (1 + wave * np.sin(phase * cycles + t * 6))
            beam(
                center + np.column_stack((np.cos(phase) * radius, np.sin(phase) * radius * a)),
                color,
                alpha,
                2,
            )

        def trace(center, width, amp, color, freq, alpha=1):
            y = (
                amp
                * np.sin(U * pi) ** 1.65
                * (np.sin(tau * freq * U + t * 6) + 0.35 * np.sin(tau * freq * 2 * U + t * 12))
            )
            beam(center + np.column_stack(((U - 0.5) * width, y)), color, alpha, 3)

        def rings(center, base, color, mode=0, amount=1, inward=False):
            # 薄く消える輪が、手前の明るい輪を塗りつぶさないようにする。
            phases = [(t * 0.93 + i / 3) % 1 for i in range(3)]
            if inward:
                phases = [1 - u for u in phases]
            for a, u in sorted((clip(u * 8) * clip((1 - u) * 3) * amount, u) for u in phases):
                pulse(
                    center - [0, base * (0.38 + 1.28 * u)],
                    base * (0.27 + 0.96 * u),
                    0.48,
                    color,
                    a,
                    0.068 if mode else 0,
                    mode,
                )

        sp = point("speaker", 0.465)
        mic = point("mic", 0.518) if "mic" in items else None
        if name in ("s01_mic", "s02_same", "s03_chip", "s04_dial", "s04b_memory", "s05_amp"):
            color, mode, alpha = CYAN, 0, 1
            radius = np.linalg.norm(sp - point("speaker", 0.465, 0.85))
            base = min(116, max(54, radius))
            if name == "s01_mic":
                alpha = clip((t - at(0) - 1) * 4)
            if name == "s03_chip":
                if t >= keys["chip"]:
                    color, mode = GOLD, 7
                alpha = clip((at(4) - 0.09 - t) * 4)
            if name == "s04_dial":
                i = int(5 * clip((t - keys["dial"] + 0.016) / 0.45))
                mode, color = ([7, 4, 8, 5, 9, 6][i], [GOLD, MINT, VIOLET, PINK, CYAN, MINT][i])
                alpha = clip((at(7) + 0.05 - t) * 3)
            if name == "s04b_memory":
                mode, color = 6, MINT
                alpha = clip((at(9) + 0.64 - t) * 2)
            if name == "s05_amp":
                mode, color = 6, MINT
                gain = clip((t - keys["amp"]) * 4)
                base = min(39 + gain * 125, (sp[1] - 53) / 2.44)
                alpha = clip(0.6 + 0.7 * sin(t * 6)) if not gain else clip((at(13) - t) * 4)
            if name in ("s02_same", "s03_chip"):
                rings(mic, base, CYAN, 0, alpha, True)
                trace(mic - [0, base * 2.44], base * 2.13, 19, CYAN, 3, alpha)
            rings(sp, base, color, mode, alpha)
            trace(sp - [0, base * 2.44], base * 2.13, 19 if not mode else 24, color, mode or 3, alpha)
        if name == "s04b_memory" and t > keys["memory"] - 0.29:
            target = point("memory", 0.239)
            start = np.array([min(465, sp[0]), max(95, sp[1] - 126)])
            fade = clip((t - keys["memory"] + 0.29) * 4) * clip((at(10) - 0.1 - t) * 4)
            for j in range(4):
                u = ((t * 1.44 + j * 0.25) % 1) * 0.86
                c = start + (target - start) * u
                trace(
                    c,
                    112 * (1 - u) + 22,
                    17 * (1 - u) + 3,
                    MINT,
                    5,
                    fade * clip(6 * u) * clip(6 * (0.86 - u)),
                )
            for i in range(4):
                c = point("memory", 0.23, -0.132 + i * 0.088, -0.23)
                pulse(c, 4, 0.84, MINT, clip((t - keys["memory"] - 0.18 * i) * 6))
        if name == "s06b_howl":
            amount = clip((keys["filter"] + 0.11 - t) * 5)
            mid = (mic + sp) * 0.5
            d = (sp - mic) * 0.5
            normal = np.array([-d[1], d[0]]) * 0.46

            def loop(u):
                a = (u + t * 0.93) * tau
                return (
                    mid
                    + np.outer(np.cos(a), d)
                    + np.outer(np.sin(a) + 0.064 * np.sin(a * 27 + t * 18), normal)
                )

            for i in range(2):
                beam(loop(U * 0.43 + i * 0.5), RED, amount, 4)
                tip = loop(np.array([i * 0.5 + 0.43]))[0]
                v = tip - loop(np.array([i * 0.5 + 0.41]))[0]
                v *= 16 / np.linalg.norm(v)
                n = np.array([-v[1], v[0]]) * 0.62
                beam([tip - v + n, tip, tip - v - n], RED, amount, 5)
            for key in (mic, sp):
                pulse(key, 57 + 7 * sin(t * 23), 0.78, RED, amount, 0.123, 19)
        if name in ("s07_noise", "s08_direct"):
            direct = name == "s08_direct"
            gate = clip((t - keys["direct"] + 0.08) * 7) if direct else 0
            center = point("direct", 0.254, 0, 0.878) if gate else mic
            if direct and not gate and t > at(21) + 0.1:
                center = np.array([270, 395])
            for i, (color, angle) in enumerate(
                zip([PINK, GOLD, VIOLET, RED], [-0.35, 0.55, pi - 0.51, pi + 0.26])
            ):
                v = np.array([cos(angle), -sin(angle)])
                n = np.array([-v[1], v[0]])
                for j in range(2):
                    u = (t * 0.79 + i * 0.31 + j * 0.5) % 1
                    dist = (1 - u) * 345 if not gate else 109 + abs(0.61 - u) * 390
                    amp = (
                        15
                        * np.sin(pi * U)
                        * (np.sin((6 + i) * tau * U + i) + 0.72 * np.sin(13 * tau * U + t * 11))
                    )
                    pts = center + np.outer(dist + 110 * U, v) + np.outer(amp, n)
                    beam(pts, color, clip(u * 9) * clip((1 - u) * 7), 3)
                if gate:
                    a = np.linspace(-0.41, 0.41, 40) + angle
                    beam(center + 100 * np.column_stack((np.cos(a), -np.sin(a))), CYAN, gate * 0.76, 2)
            if gate:
                axis = center - point("direct", 0.254)
                axis /= np.linalg.norm(axis)
                side = np.array([-axis[1], axis[0]])
                for j in range(4):
                    u = (t * 0.86 + j * 0.25) % 1
                    off = axis * (25 + u * 256)
                    pts = (
                        center
                        + off
                        + np.outer((U - 0.5) * (72 + u * 95), side)
                        + np.outer(13 * np.sin(U * pi), axis)
                    )
                    beam(pts, MINT, gate * clip((1 - u) * 5))
        for key, when in keys.items():
            if when is None or not 0 <= t - when < 0.56:
                continue
            u = (t - when) / 0.56
            c = point(key, 0.19 if key == "board" else 0.29)
            pulse(c, 62 + 94 * u, 0.69, CYAN, (1 - u) ** 1.5)
        if name == "s08_direct":
            layer = cv2.convertScaleAbs(layer, alpha=clip((at(22) - 0.1 - t) * 4))
        if not layer.any():
            return
        small = cv2.resize(layer, (w // 3, h // 3), interpolation=cv2.INTER_AREA).astype("f")
        glow = cv2.GaussianBlur(small, (0, 0), 2.1) * 0.82 + cv2.GaussianBlur(small, (0, 0), 6.7) * 0.88
        alpha = layer.max(axis=2, keepdims=True).astype("f") / 255
        # 色の違いが白飛びしないよう、光量に応じて地の色を抑える。
        bloom = cv2.resize(glow, (w, h))
        halo = np.minimum(0.72, bloom.max(axis=2, keepdims=True) / 160)
        rgb = (src * (1 - halo) + bloom) * (1 - alpha) + layer
        if not cv2.imwrite(path, np.clip(rgb, 0, 255).astype("uint8"), [cv2.IMWRITE_PNG_COMPRESSION, 2]):
            raise OSError(path)

    return overlay
