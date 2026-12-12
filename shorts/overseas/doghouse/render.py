"""Generate the look-development frames and contact sheets."""

import argparse
import json
import random
import time
from math import pi

from captions import Captions
from dog import dog, pose
from house import House, build
from look import WORK, Camera, Scene, rx, rz, vec
from PIL import Image, ImageDraw
from yard import bowl, yard

KEYS = ["k1_porch", "k2_rain", "k3_house", "k4_snow", "k5_plan", "k6_summer"]


def weather(im, season, frame=0, keep=()):
    rng = random.Random(53)
    w = im.width
    s = w / 1080
    fx = Image.new("RGBA", im.size)
    d = ImageDraw.Draw(fx)
    for _ in range(260 if season == "rain" else 355):
        k = rng.uniform(0.4, 1.1)
        x = (rng.uniform(0, 1080) - frame * k * (12 if season == "rain" else 3)) % 1080
        y = (rng.uniform(0, 1920) + frame * k * (83 if season == "rain" else 9)) % 1920
        if any(l < x < r and t < y < b for _, (l, t, r, b) in keep):
            continue
        if season == "rain":
            d.line(
                (x * s, y * s, (x - 13 * k) * s, (y + 68 * k) * s),
                fill=(201, 229, 255, int(168 * k)),
                width=max(1, round(3 * s * k)),
            )
        else:
            q = k * k * 8
            d.ellipse(
                ((x - q) * s, (y - q) * s, (x + q) * s, (y + q) * s),
                fill=(247, 252, 255, int(230 * k)),
            )
    im.paste(fx, (0, 0), fx)


def key(i, w=1080):
    t = time.perf_counter()
    season = ["day", "rain", "day", "winter", "snow", "summer"][i - 1]
    sc = Scene(season)
    yard(sc, detail=i != 5, close=i <= 2)
    keep = []

    def pup(cam, r, p, yaw, rad=0.153):
        head = dog(sc, r, p, yaw, h=0.0031 if w > 540 else 0.0044)
        x, y = cam.project(head)
        a = rad * 1080 / cam.span
        keep.append(("face", (x - a, y - a, x + a, y + a * 0.88)))

    if i == 1:
        cam = Camera((-1.93, 1.58, 0.34), (-0.50, -1, 0.30), 1.54)
        r = pose("walk", 0.247)
        r.axes = (*r.axes[:2], rz(0.59) @ rx(-0.14))
        pup(cam, r, (-1.89, 1.58, 0), 0.38)
    if i == 2:
        cam = Camera((-1.92, 1.79, 0.267), (0.16, -1, 0.255), 1.072)
        r = pose("shiver", 0.04)
        r.blink = 0.1
        r.axes = (*r.axes[:2], rz(0.27) @ rx(0.04))
        pup(cam, r, (-1.97, 1.84, 0.014), pi - 0.38)
        mud = sc.mat("9e5b39", "5d3231", 0.20, 61, lit=0.35)
        for (front, side), paw in r.paws.items():
            q = vec(-1.97, 1.84, 0.016) + rz(pi - 0.38) @ paw
            sc.oval(q, (0.079, 0.081, 0.012), mud)
            for k in range(3):
                sc.oval(
                    q + [side * 0.02 * k, -0.069 + 0.01 * k, 0.006 + 0.003 * k],
                    (0.014, 0.012, 0.018),
                    mud,
                    n=12,
                )
    if i == 3:
        p = vec(0.04, -1.29, 0)
        cam = Camera((0.04, -0.94, 0.266), (0.458, -1, 0.319), 2.71)
        build(sc, House(), p)
        pup(cam, pose("sit"), p + [-0.31, -0.26, 0], pi + 0.19)
        bowl(sc, p + [0.50, -0.238, 0], 1.17)
    if i == 4:
        p = vec(0, -0.91, 0)
        cam = Camera((0.05, -0.83, 0.382), (-0.22, -1, 0.167), 1.082)
        c = House(entry=0, divider=0, flap=None)
        build(sc, c, p)
        r = pose("chin")
        r.blink = 0.12
        r.worried = True
        for side in [-1, 1]:
            r.paws[1, side][2] = c.sill - c.straw
        r.head[2] += 0.016
        r.ears = ((0.42, 0.22), (0.68, 0.35))
        pup(cam, r, p + [0, 0.235, c.bed + 0.001], pi + 0.08)
    if i == 5:
        p = vec(0, -0.61, 0)
        cam = Camera((0, -0.156, 0.38), (0.016, -0.30, 1), 1.84)
        c = House(roof=None, flap=None)
        build(sc, c, p)
        pup(cam, pose("curl"), p + [-0.313, 0.578, c.bed], 0.04)
        part = cam.project(p + [c.split, c.divider * 0.58, c.floor + 0.553])
        keep.append(("partition", (*list(part - [25, 122]), *list(part + [25, 122]))))
    if i == 6:
        p = vec(1.021, -1.211, 0)
        cam = Camera((0.995, -0.851, 0.264), (-0.178, -1, 0.336), 2.58)
        build(sc, House(flap=None), p)
        r = pose("down")
        r.tongue = 0.75
        r.mouth = 1
        r.axes = (*r.axes[:2], rz(0.5) @ rx(0.12))
        pup(cam, r, p + [-0.137, -0.329, 0], pi - 1.03)
        bowl(sc, p + [0.519, -0.395, 0], 1.18)
    im = sc.render(cam, w, w * 16 // 9, 2, shadow_span=cam.span * 2.95)
    if i in (2, 4):
        weather(im, season, keep=keep)
    cap = Captions(im, keep)
    if i == 5:
        cap.ring(part, (69, 147))
        cap.arrow(
            cam.project(p + [c.entry, -0.162, 0.27]),
            cam.project(p + [c.entry, 0.991, 0.27]),
            20,
        )
        cap.label("THE WINDBREAK", "name", (618, 386))
    if i in (2, 4, 6):
        cap.label({2: "NIGHT 1", 4: "JANUARY", 6: "SUMMER"}[i], "heading")
    cap.label(["under", "mud", "shelter", "cold", "turns", "shade"][i - 1])
    name = KEYS[i - 1]
    path = WORK / (name + ".png" if w == 1080 else name + "_small.png")
    im.save(path, compress_level=3)
    sec = time.perf_counter() - t
    print(name, round(sec, 3), [c["risks"] for c in cap.report], flush=True)
    return {"seconds": sec, "text": cap.report, "protected": keep}


def scenes(width, ids):
    result = {}
    for i in ids:
        result[KEYS[i - 1]] = key(i, width)
    if width == 1080 and len(ids) == 6:
        (WORK / "timings.json").write_text(json.dumps(result, indent=2))
    if width != 1080:
        a = Image.new("RGB", (3 * width, 2 * width * 16 // 9))
        for i, k in enumerate(KEYS):
            path = WORK / (k + "_small.png")
            if path.exists():
                a.paste(Image.open(path), ((i % 3) * width, (i // 3) * width * 16 // 9))
        a.save(WORK / "keys.png")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--width", type=int, default=1080)
    parser.add_argument("ids", nargs="*", type=int)
    args = parser.parse_args()
    scenes(args.width, args.ids or range(1, 7))
