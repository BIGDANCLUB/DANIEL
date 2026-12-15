"""Run with --resume. Each frame and its caption audit are committed atomically."""

from cat import CAT_STYLE, FRAMES, HERE, W

# isort: split
# The episode bootstrap above makes the shared rendering modules importable.

import argparse
import bisect
import itertools
import json
import shutil
import time
from math import pi, sin
from multiprocessing import Pool

import numpy as np
from birds import CREAM, title, vec
from PIL import Image, ImageDraw
from render import weather

from script import LINES, words
from stage import scene
from surface_check import audit, prepare
from titles import Captions

TIMING = json.loads((HERE / "timing.json").read_text())
DURATION = TIMING["duration"]
COUNT = round(DURATION * 30)
WORDS = [w for l in TIMING["lines"] for w in l["words"]]


def slots():
    blocks = []
    for j, w in enumerate(WORDS):
        blocks.append((w["start"] * 30 - 1 - 3 * j if j else 0, 1))
        while len(blocks) > 1 and blocks[-1][0] < blocks[-2][0]:
            y, n = blocks.pop()
            x, m = blocks.pop()
            blocks.append(((x * m + y * n) / (m + n), m + n))
    result = []
    for x, n in blocks:
        result.extend(round(x) + 3 * k for k in range(len(result), len(result) + n))
    return result


SLOTS = slots()
SCENES = [row["scene"] for row in LINES]
START = [
    SLOTS[sum(len(l["words"]) for l in TIMING["lines"][:i])] for i in range(len(SCENES))
] + [COUNT]


def beat(i):
    j = bisect.bisect_right(START, i) - 1
    return j, (i - START[j]) / (START[j + 1] - START[j])


def light():
    y, x = np.ogrid[-1:1:320j, -1:1:320j]
    a = np.maximum(0, 1 - x * x - y * y) ** 1.55
    return Image.fromarray((a * 255).astype("uint8"))


def glow(cap, pt, rx, ry, power=0.53, blue=False):
    if power <= 0 or min(rx, ry) < 2:
        return
    im = cap.image
    s = cap.scale
    left, top = np.round((pt - [rx, ry]) * s).astype(int)
    size = round(2 * rx * s), round(2 * ry * s)
    mask = light().point(lambda v: v * power).resize(size, Image.Resampling.BILINEAR)
    area = (left, top, left + size[0], top + size[1])
    layer = im.crop(area)
    # Preserve the black outlines and brown fur under the warm pool of light.
    layer = layer.point(
        [
            min(255, round(i * f))
            for f in ((0.63, 0.89, 1.36) if blue else (1.92, 1.28, 0.74))
            for i in range(256)
        ]
    )
    im.paste(layer, area, mask)
    im.paste("#589aed" if blue else "#ff9821", area, mask.point(lambda x: x * 0.32))


def draw(i, w=1080, layout=False):
    j, u = beat(i)
    c = SCENES[j]
    s, cam, fx = scene(c, u, i / 30)
    if layout:
        im = Image.new("RGB", (108, 192))
    else:
        prepare(s)
        im = s.render(
            cam, w, w * 16 // 9, 1, line=w * 0.00368, shadow_span=cam.span * 2.33
        )
    boxes = []
    for h in getattr(s, "heads", []):
        p = cam.project(h)
        boxes.append(("head", (*p.min(0), *p.max(0))))
    cap = Captions(im, boxes.copy())

    def label(txt, kind, x, y, age=12):
        report = cap.label(txt, kind, (x, y), age=age, max_right=948)
        cap.keep.append((kind, report))

    age = i - START[j]
    if c in (
        "storm",
        "return",
        "guest",
        "eyes",
        "size",
        "pass",
        "stuck",
        "door",
        "wind",
        "tip",
        "tie",
        "flap",
        "gust",
        "tied",
        "perfect",
        "pets",
    ):
        keep = list(boxes)
        if c in ("size", "door", "guest"):
            keep.append(("entrance", (188, 170, 891, 1370)))
        elif c in ("stuck", "pass", "storm") and cam.span < 1:
            keep.append(
                (
                    "interior",
                    (
                        cam.project((-0.372, 0, 0))[0],
                        0,
                        1080,
                        cam.project((0, 0, 0))[1],
                    ),
                )
            )
        weather(im, "snow", i, keep)
    for effect, *a in fx:
        if effect in ("glow", "cool"):
            glow(
                cap,
                cam.project(a[0]),
                1080 * a[1] / cam.span,
                1080 * a[2] / cam.span,
                a[3],
                effect == "cool",
            )
        if effect == "wind":
            cap.wind(cam.project(a[0]), cam.project(a[1]), i * 0.051, 13)
        if effect == "ring":
            cap.ring(cam.project((0, 0, 0.235)), (178, 141), min(11, age + 1))
        if effect == "pair":
            label("HAY", "heading", 278, 468)
            label("STRAW", "heading", 778, 468)
        if effect == "stress":
            point = cam.project(a[0])
            for m in (-1, 0, 1):
                cap.stroke(
                    [point + [23 * m, -12], point + [44 * m, -56]], 10, "#fff3bb"
                )
        if effect == "spark":
            pt = cam.project(a[0])
            for off, k in [([0, 0], 1), ([60, -40], 0.57), ([-21, -82], 0.42)]:
                p = pt + off
                rad = 54 * k * sin(pi * a[1])
                if rad > 3:
                    for z in (vec(0, rad), vec(rad * 0.69, 0)):
                        cap.stroke([p - z, p + z], 14 * k, "#fff789")
        if effect == "dim":
            point, end = map(cam.project, a[:2])
            tick = (
                np.array([0, 21])
                if len(a) == 2 or a[2] != "height"
                else np.array([21, 0])
            )
            if len(a) > 3 and a[3] < 1:
                label("6 in", "inch", 525, 274)
                label("about 15 cm", "cm", 525, 380)
                continue
            for weight, color in [(17, "#432335"), (9, "#ffce28")]:
                for aa, bb in [
                    (point, end),
                    (point - tick, point + tick),
                    (end - tick, end + tick),
                ]:
                    cap.stroke([aa, bb], weight, color)
            if len(a) > 2 and a[2] != "measure":
                continue
            label("6 in", "inch", 525, 274)
            label("about 15 cm", "cm", 525, 380)
    row = LINES[j]
    if row["heading"]:
        label(row["heading"], "heading", 512, 277, age)
    if row["label"] and "/" not in row["label"]:
        label(row["label"], "name", 511, 319)
    word = bisect.bisect_right(SLOTS, i) - 1
    txt = WORDS[word]["word"]
    label(txt, "word", 531, 1450, i - SLOTS[word])
    report = {"scene": c, "labels": cap.report, "heads": [list(b) for name, b in boxes]}
    if w == 1080 and not layout:
        report["audit"] = audit(s, cam, im, cap.report)
    for field in ["clearance", "contact", "flap_gap"]:
        if hasattr(s, field):
            report[field] = getattr(s, field)
    return im, report


def frame(i):
    a = FRAMES / f"{i:06}"
    if shutil.disk_usage(W).free < 720_000_000:
        raise RuntimeError("Low disk space")
    im, r = draw(i)
    im.save(a.with_suffix(".part.png"), compress_level=1)
    a.with_suffix(".part.json").write_text(json.dumps(r))
    a.with_suffix(".part.json").replace(a.with_suffix(".json"))
    a.with_suffix(".part.png").replace(a.with_suffix(".png"))
    return i


def panel(i):
    im, r = draw(i, 252)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 252, 22), "#201c32")
    title(d, 9, 10, 15, f'{i}   {i/30:.2f}   {r["scene"]}', CREAM, "lm")
    return im


def preview(indices, name="proof", cols=5):
    with Pool(4) as pool:
        for j in range(0, len(indices), cols * 4):
            out = Image.new("RGB", (252 * cols, 448 * 4), "#fef6e4")
            for k, im in enumerate(pool.imap(panel, indices[j : j + cols * 4])):
                out.paste(im, (252 * (k % cols), 448 * (k // cols)))
            out.save(W / f"{name}{j//(cols*4)}.jpg", quality=94)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--resume", action="store_true")
    p.add_argument("--preview", action="store_true")
    p.add_argument("--jobs", type=int, default=4)
    p.add_argument("--scenes", nargs="+")
    p.add_argument("--from", dest="first", type=float, default=0)
    p.add_argument("--to", type=float, default=DURATION)
    args = p.parse_args()
    if args.preview:
        return preview([int(a * 0.48 + b * 0.52) for a, b in itertools.pairwise(START)])
    assert [w["word"] for w in WORDS] == words(" ".join(l["text"] for l in LINES))
    stamp = FRAMES / "identity.txt"
    key = "v2:" + CAT_STYLE + TIMING["sha256"]
    if stamp.exists() and stamp.read_text() != key:
        raise RuntimeError("Move previous frames before changing style or narration.")
    stamp.write_text(key)
    frames = [
        i
        for i in range(round(args.first * 30), min(COUNT, round(args.to * 30)))
        if (not args.scenes or SCENES[beat(i)[0]] in args.scenes)
        and not (
            args.resume
            and (FRAMES / f"{i:06}.png").exists()
            and (FRAMES / f"{i:06}.json").exists()
        )
    ]
    start = time.time()
    with Pool(args.jobs) as pool:
        for j, i in enumerate(pool.imap_unordered(frame, frames, 2)):
            if j % 60 == 0 or j + 1 == len(frames):
                print(j + 1, len(frames), i, round(time.time() - start, 1), flush=True)


if __name__ == "__main__":
    main()
