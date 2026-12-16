"""Run with --resume. Each frame and its caption audit are committed atomically."""

from studio import CAT_STYLE, FRAMES, HERE, W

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


def sunlight(im, u, summer):
    """Fan of softly feathered shafts, brightest at the upper left of the garden."""
    y, x = np.mgrid[0:1:384j, 0:1:216j]
    fall = np.clip(1.04 - 1.43 * y, 0, 1) ** 1.4
    a = (x + 0.16) / (y + 0.21)
    rays = sum(
        np.exp(-(((a - c - 0.022 * sin(4 * u)) / width) ** 6))
        for c, width in [(0.47, 0.1), (0.92, 0.19), (1.22, 0.038), (1.72, 0.14)]
    )
    glow = 0.74 * np.exp(-3.9 * x * x - 12 * y * y) + 0.40 * rays * fall
    mask = Image.fromarray(
        np.clip(glow * (222 if summer else 158), 0, 255).astype("uint8")
    )
    im.paste(
        "#fff3ad", (0, 0, *im.size), mask.resize(im.size, Image.Resampling.BILINEAR)
    )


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
        if c in ("morning", "plain", "loop", "where", "days"):
            sunlight(im, u if c != "loop" else 1 - u, c == "morning")
    boxes = []
    for h in getattr(s, "heads", []):
        p = cam.project(h)
        boxes.append(("head", (*p.min(0), *p.max(0))))
    keep = boxes.copy()
    for name, h in getattr(s, "protect", []):
        p = cam.project(h)
        keep.append((name, (*p.min(0), *p.max(0))))
    cap = Captions(im, keep)

    def label(txt, kind, x, y, age=12):
        report = cap.label(txt, kind, (x, y), age=age, max_right=948)
        cap.keep.append((kind, report))

    age = i - START[j]
    for effect, *a in fx:
        if layout:
            continue
        if effect == "ring":
            cap.ring(cam.project(a[0]), a[1], min(10, age + 1))
        if effect == "back":
            for x in [230, 311]:
                cap.stroke([(x, 289), (x - 54, 330), (x, 371)], 19, "#ffffff")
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
        if effect == "measure":
            x, y = cam.project(a[0])
            q = a[1] * 540 / cam.span
            cap.stroke(
                [
                    (x - q, y - 15),
                    (x - q, y + 15),
                    (x - q, y),
                    (x + q, y),
                    (x + q, y - 15),
                    (x + q, y + 15),
                ],
                9,
                "#fff8c2",
            )
        if effect == "wave":
            for dx in [-28, 24]:
                pt = cam.project(a[0])
                cap.stroke(
                    [
                        pt + [dx + 8 * sin(i * 0.31 + z * 0.077), -z]
                        for z in range(0, 114, 4)
                    ],
                    7,
                    "#fff5cf",
                )
    row = LINES[j]
    if row["heading"]:
        label(row["heading"], "heading", 353 if c == "rewind" else 512, 178, age)
    if row["label"] and "/" not in row["label"]:
        label(row["label"], "name", 511, 193, age)
    word = bisect.bisect_right(SLOTS, i) - 1
    txt = WORDS[word]["word"]
    label(txt, "word", 531, 1450, i - SLOTS[word])
    report = {"scene": c, "labels": cap.report, "heads": [list(b) for name, b in boxes]}
    report["checks"] = {}
    if hasattr(s, "animal"):
        report["checks"]["floor"] = [float(s.animal[:, 2].min()) + 0.002]
    if w == 1080 and not layout:
        report["audit"] = audit(s, cam, im, cap.report)
    report["checks"].update(getattr(s, "checks", {}))
    return im, report


def frame(i):
    a = FRAMES / f"{i:06}"
    if shutil.disk_usage(W).free < 720_000_000:
        raise RuntimeError("Low disk space")
    im, r = draw(i)
    im.save(a.with_suffix(".part.webp"), lossless=True, method=0)
    if a.with_suffix(".part.webp").stat().st_size > 453000:
        im.save(a.with_suffix(".part.webp"), lossless=True, method=1)
    a.with_suffix(".part.json").write_text(json.dumps(r))
    a.with_suffix(".part.json").replace(a.with_suffix(".json"))
    a.with_suffix(".part.webp").replace(a.with_suffix(".webp"))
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
    key = "lb:" + CAT_STYLE + TIMING["sha256"]
    if stamp.exists() and stamp.read_text() != key:
        raise RuntimeError("Move previous frames before changing style or narration.")
    stamp.write_text(key)
    frames = [
        i
        for i in range(round(args.first * 30), min(COUNT, round(args.to * 30)))
        if (not args.scenes or SCENES[beat(i)[0]] in args.scenes)
        and not (
            args.resume
            and (FRAMES / f"{i:06}.webp").exists()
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
