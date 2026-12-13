"""One blocking pass, sampled by both cameras. All footfalls are in yard space."""

import argparse
import json
import subprocess
import time
from hashlib import sha256
from math import atan, cos, floor, pi, sin
from pathlib import Path

import numpy as np
from dog import Rig, dog
from house import House, build, walkway, RAMP_RUN, RAMP_RISE
from look import WORK, Camera, Scene, rx, ry, rz, vec
from PIL import Image

C = House(roof=None, flap=None, ramp=True, sill=0.045)
RADIUS = 0.354
Y0 = 0.586
FIRST = Y0 + 0.424
LAST = FIRST + pi * RADIUS
LENGTH = LAST - 0.006
FRAMES = 144


def smooth(x):
    x = min(1, max(0, x))
    return x * x * (3 - 2 * x)


def track(s):
    a = np.clip((s - FIRST) / RADIUS, 0, pi)
    x = C.entry + RADIUS * (cos(a) - 1)
    y = Y0 + sin(a) * RADIUS + min(s - FIRST, 0) - max(0, s - LAST)
    return vec(x, y, C.ground(y)), float(a)


def level(p):
    return walkway(p[:, 1], C.bed)


def sample(t, route=track):
    # Soft acceleration and braking. Keep stepping through the brake.
    u = max(0, min(1, t / 3.86))
    b = 0.085
    dist = (
        u * u / (2 * b)
        if u < b
        else 1 - b - (1 - u) ** 2 / (2 * b) if u > 1 - b else u - b / 2
    )
    d = dist * LENGTH / (1 - b)
    shoulder_fall = smooth((t - 3.78) / 0.57)
    hip_fall = smooth((t - 4.04) / 0.54)
    rest = smooth((t - 4.08) / 0.67)
    cycle = 0.302
    stride = d / cycle
    feet = {}
    pads = {}
    locked = {}

    def plant(at, front, side):
        p, angle = route(at + (0.17 if front else -0.17))
        p += rz(angle) @ vec(0.071 * side, 0, 0)
        p[2] = C.ground(p[1])
        return p, angle

    for front in (0, 1):
        for side in (-1, 1):
            key = front, side
            phase = (0.5 if side == 1 else 0) + (0.41 if front else 0)
            q = stride + phase
            a = (floor(q) - phase + 0.28) * cycle
            p, angle = plant(min(a, LENGTH), front, side)
            nxt, end = plant(min(a + cycle, LENGTH), front, side)
            interval = (q % 1 - 0.56) / 0.44
            k = smooth(interval)
            lift = 0.047 * sin(pi * max(0, interval)) ** 2
            p = p * (1 - k) + nxt * k
            angle = angle * (1 - k) + end * k
            start = (3.69 if front else 3.99) + 0.11 * (side == 1)
            reach = smooth((t - start) / 0.36)
            target, final = route(LENGTH)
            target += rz(final) @ vec(
                (0.068 if front else 0.103) * side, 0.291 if front else -0.071, 0
            )
            feet[key] = p * (1 - reach) + target * reach
            angle = angle * (1 - reach) + final * reach
            feet[key][2] = (
                C.ground(feet[key][1]) + lift * (1 - reach) + 0.032 * sin(pi * reach)
            )
            tilt = atan(RAMP_RISE / RAMP_RUN) if -RAMP_RUN < feet[key][1] < 0 else 0
            pads[key] = rx(tilt) @ rz(angle)
            locked[key] = reach == 1 or (interval <= 0 and reach == 0)
    hip, A = route(d - 0.164)
    shoulder, B = route(d + 0.148)
    head, D = route(d + 0.239)
    bounce = 0.005 * sin(4 * pi * stride) * smooth(t / 0.28) * (1 - shoulder_fall)
    hip[2] += 0.209 - 0.101 * hip_fall + bounce
    shoulder[2] += 0.224 - 0.109 * shoulder_fall - bounce + 0.002 * rest * sin(t * 6)
    duck = (
        0.045
        * smooth((head[1] + 0.28) / 0.25)
        * (1 - smooth((head[1] - 0.105) / 0.25))
        * (d < FIRST)
    )
    head[2] = shoulder[2] + 0.146 - 0.065 * rest - duck
    head += rz(D) @ vec(0, 0.032 * rest, 0)
    pitch = -0.09 - 0.22 * duck / 0.045 + 0.015 * cos(stride * pi * 2) - 0.08 * rest
    blink = max(
        0, 1 - abs(t - 1.02) * 12, 1 - abs(t - 2.7) * 13, smooth((t - 4.49) / 0.19)
    )
    rig = Rig(
        hip,
        shoulder,
        head,
        (rz(A), rz(B), rz(D) @ rx(pitch)),
        feet,
        blink,
        (
            (0.36 + 0.07 * cos(8 * t), 0.12 + duck * 6),
            (0.41 + 0.05 * sin(11 * t), 0.11 + duck * 6),
        ),
        0.55 * (1 - rest),
        0,
        0.40 * sin(10 * t) * (1 - rest),
        fold=hip_fall,
        feet=pads,
    )
    return rig, locked


def inspect(v):
    x, y, z = v[:, :3].T

    # Minimum distance to solid wood volumes, accounting for post/lining thickness.
    def rect(x0, x1, y0, y1):
        return np.maximum.reduce([x0 - x, x - x1, y0 - y, y - y1]).min()

    wall = min(
        rect(-1, C.entry - C.opening / 2, -0.032, 0.073),
        rect(C.entry + C.opening / 2, 1, -0.032, 0.073),
        rect(-1, -C.width / 2 + 0.073, 0, C.depth),
        rect(C.width / 2 - 0.073, 1, 0, C.depth),
        rect(-1, 1, C.depth - 0.073, C.depth + 0.03),
    )
    divider = rect(C.split - 0.026, C.split + 0.026, 0, C.divider + 0.019)
    door = np.max(z[(y >= -0.04) & (y < 0.073)], initial=0)
    return [
        float(wall),
        float(divider),
        float(C.floor + C.sill + C.doorway - door),
        float((z - level(v)).min()),
    ]


def frame(i, h=0.0044, cut=1):
    t = i / 30
    rig, locked = sample(t)
    sc = Scene("day")
    dog(sc, rig, h=h, support=level)
    stats = inspect(np.concatenate(sc.verts))
    sc.box((0, 0, -0.012), (10, 10, 0.024), sc.mat("b6d998", "77ae85", 0))
    for j in range(31):
        x = 1.36 * sin(13.2 * j)
        y = 1.62 * cos(11.3 * j)
        if abs(x) < 0.82 and y > -0.14 or abs(x - C.entry) < 0.31:
            continue
        for k in (-1, 1):
            sc.oval(
                (x + k * 0.018, y, 0.019),
                (0.011, 0.006, 0.032),
                sc.mat("74ad65", width=0),
                ry(k * 0.61),
                n=8,
            )
    from dataclasses import replace

    build(sc, replace(C, cut=cut))
    return sc, rig, locked, stats


def cameras(i):
    u = smooth((i / 30 - 1.07) / 2.88)
    return [
        Camera((0, 0.30, 0.12), (0, 0, 1), 1.88),
        Camera(
            (0.365 - 0.57 * u, -0.13 + 0.66 * u, 0.382),
            (0.46 - 0.58 * u, -1, 0.47 + 0.42 * u),
            1.31 + 0.08 * u,
        ),
    ]


def run(preview, width):
    height = width * 16 // 9
    start = time.perf_counter()
    if preview:
        sheet = Image.new("RGB", (width * 6, height * 2))
    else:
        files = ["look.py", "dog.py", "house.py", "motion.py", "raster.cpp"]
        stamp = sha256(
            b"".join(Path(__file__).with_name(f).read_bytes() for f in files)
        ).hexdigest()[:12]
        cache = WORK / f"motion_{width}_{stamp}"
        cache.mkdir(exist_ok=True)
    stats = []
    prev = {}
    drift = []
    for j, i in enumerate([0, 26, 51, 72, 100, 143] if preview else range(FRAMES)):
        sc, r, locked, test = frame(i)
        stats.append(test)
        for key, p in r.paws.items():
            if locked[key] and key in prev:
                drift.append(float(np.linalg.norm(p - prev[key])))
        prev = {key: p for key, p in r.paws.items() if locked[key] and not preview}
        for k, cam in enumerate(cameras(i)):
            if not preview:
                output = cache / f"{k}_{i:03}.png"
                if output.exists():
                    continue
            if k and i > 48:

                sc, _, _, _ = frame(i, cut=1 - 0.88 * smooth((i - 48) / 33))
            im = sc.render(
                cam,
                width,
                height,
                ss=1 if preview else 2,
                line=max(1.35, width * 0.00333),
            )
            if preview:
                sheet.paste(im, (j * width, k * height))
            else:
                temp = cache / "writing.png"
                im.save(temp, compress_level=1)
                temp.replace(output)
        if i % 10 == 0 or preview:
            print(i, round(time.perf_counter() - start, 1), test, flush=True)
    if preview:
        sheet.save(WORK / "blocking.png")
    else:
        for k, name in enumerate(["top", "door"]):
            temp = cache / "writing.mp4"
            subprocess.run(
                [
                    "ffmpeg",
                    "-loglevel",
                    "error",
                    "-y",
                    "-framerate",
                    "30",
                    "-i",
                    str(cache / f"{k}_%03d.png"),
                    "-an",
                    "-c:v",
                    "libx264",
                    "-threads",
                    "4",
                    "-preset",
                    "veryfast",
                    "-crf",
                    "15",
                    "-pix_fmt",
                    "yuv420p",
                    "-movflags",
                    "+faststart",
                    str(temp),
                ],
                check=True,
            )
            temp.replace(WORK / f"motion_{name}.mp4")
        results = {
            "frames": FRAMES,
            "width": width,
            "locked_samples": len(drift),
            "max_drift": max(drift),
            "columns": ["wall", "divider", "lintel", "floor"],
            "minima": np.min(stats, 0).tolist(),
            "distances": stats,
        }
        (WORK / "clearance.json").write_text(json.dumps(results, indent=2))
        print(results["minima"], max(drift))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--preview", action="store_true")
    parser.add_argument("--width", type=int, default=1080)
    a = parser.parse_args()
    run(a.preview, a.width)
