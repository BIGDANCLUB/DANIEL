"""Run with --resume. Each frame and its caption audit are committed atomically."""

from fish import FISH_STYLE
from studio import FRAMES, HERE, V2 as W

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
from stage import shot
from room import plate
from look import ptr
from surface_check import LIB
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


def audit_image(c, im, labels):
    """CS-005 connectivity pass on the cached 3D board projection and the composite.
    Exclude the actual alpha silhouette of the pet, not its bounding box.
    The props, glass and water all have contour inks above the cutoff.
    """
    buf, boards = plate(c.window)
    # Exclude the reprojected plate ink at pre-existing 3D edges.
    # Use the uncomposited plate for the outline test, including partially covered contours.
    import cv2

    rgb = np.asarray(im)
    m = boards | (1 - cv2.inRange(buf, (0, 0, 0, 255), (55, 55, 55, 255)) // 255)
    m[:3] = m[-3:] = 0
    m[:, :3] = m[:, -3:] = 0
    for x, y, alpha in c.patches:
        h, w = alpha.shape
        assert x > 0 and y > 0 and x + w < 1080 and y + h < 1920, (x, y, w, h)
        m[y : y + h, x : x + w][alpha > 0] = 0
    for label in labels:
        x, y, r, b = map(round, label["peak"])
        m[max(0, y - 12) : b + 13, max(0, x - 12) : r + 13] = 0

    def check(mask):
        filled = np.zeros(1, np.int32)
        raw = LIB.black_pixels(ptr(mask), ptr(rgb), 1080, 1920, ptr(filled))
        return [int(raw), int(np.count_nonzero(mask)), int(filled[0])]

    return check(m), check(m & plate(c.window)[1])


def draw(i, w=1080, layout=False):
    j, u = beat(i)
    n = SCENES[j]
    c = shot(n, u, i / 30)
    row = LINES[j]
    im = c.image()
    cap = Captions(im, [("fish", a) for a in c.boxes])
    age = i - START[j]

    def label(txt, kind, x, y, age):
        box = cap.label(txt, kind, (x, y), age=age)
        cap.keep.append((kind, box))

    if row["heading"]:
        label(
            row["heading"],
            "heading",
            353 if n == "rewind" else 512,
            142 if n == "volume" else 178,
            age,
        )
    if row["label"]:
        label(row["label"], "name", 511, 193, age)
    if n == "compare":
        label("THEN", "heading", 268, 289, age)
        label("NOW", "heading", 800, 289, age)
    if n == "volume":
        label("at least 20 gal", "inch", 512, 245, age)
        label("(about 75 L)", "cm", 512, 350, age)
    word = bisect.bisect_right(SLOTS, i) - 1
    label(WORDS[word]["word"], "word", 531, 1450, i - SLOTS[word])
    # Require a completely uniform background under the full bouncing word,
    # including outline, ascenders, descenders and an extra eight-pixel guard.
    x0, y0, x1, y1 = cap.report[-1]["peak"]
    field = c.buf[int(y0) - 8 : int(y1) + 10, int(x0) - 8 : int(x1) + 10, :3]
    delta = int(np.max(np.ptp(field.reshape(-1, 3), axis=0)))
    c.checks["plain_backdrop"] = [-delta]
    for box in c.boxes:
        x, y, r, b = box
        if c.close:
            c.checks.update(
                width=[float(r - x - 324)],
                height=[float(min((b + y) / 2 - 768, 960 - (b + y) / 2))],
            )
    report = dict(
        scene=n, labels=cap.report, heads=c.heads, checks=c.checks, close=c.close
    )
    if w == 1080:
        report["audit"], report["board"] = audit_image(c, im, cap.report)
    else:
        im = im.resize((w, w * 16 // 9), Image.Resampling.LANCZOS)
    return im, report


def frame(i):
    a = FRAMES / f"{i:06}"
    if shutil.disk_usage(W).free < 720_000_000:
        raise RuntimeError("Low disk space")
    im, r = draw(i)
    im.save(a.with_suffix(".part.webp"), lossless=True, method=0)
    if a.with_suffix(".part.webp").stat().st_size > 415000:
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
    key = "gf:v2:" + FISH_STYLE + TIMING["sha256"]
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
            if j % 180 == 0:
                from budget import guard

                guard(410_000_000)
            if j % 90 == 0 or j + 1 == len(frames):
                print(j + 1, len(frames), i, round(time.time() - start, 1), flush=True)


if __name__ == "__main__":
    main()
