"""Run with --resume. Each frame and its caption audit are committed atomically."""

from stage import *
from script import LINES, words
import argparse, bisect, json, time, hashlib
from multiprocessing import Pool
from functools import lru_cache
from captions import check
from wood_bh import prepare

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
        weather(im, cam, i / 30, s.weather)
    boxes = []
    for h in getattr(s, "heads", []):
        p = cam.project(h)
        boxes.append(("head", (*p.min(0), *p.max(0))))
    cap = Captions(im, boxes.copy())

    def label(txt, kind, x, y, age=12):
        report = cap.label(txt, kind, (x, y), age=age, max_right=948)
        cap.keep.append((kind, report))

    age = i - START[j]
    for effect, p, v, *a in fx:
        point = cam.project(p)
        if effect == "star":
            glint(cap, *point, v)
        if effect == "stress":
            for m in (-1, 0, 1):
                cap.stroke([point + [17 * m, -20], point + [34 * m, -53]], 8, "#fff3bb")
        if effect == "ring":
            cap.ring(point, (156, 107))
        if effect == "heat":
            cap.wind(point, cam.project(v), i * 0.051, 13, heat=not a[0])
        if effect == "dim":
            end = cam.project(v)
            if c == "cone":
                point[1] = end[1] = 1276
                point[0], end[0] = 106, 974
            else:
                point[1] = end[1] = 965
            for weight, color in [(11, "#432335"), (5, "#ffce28")]:
                for aa, bb in [
                    (point, end),
                    (point - [0, 19], point + [0, 19]),
                    (end - [0, 19], end + [0, 19]),
                ]:
                    cap.stroke([aa, bb], weight, color)
            inch, cm = LINES[j]["label"].split(" / ")
            label(inch, "inch", 525, 355)
            label(cm, "cm", 525, 434)
    row = LINES[j]
    if row["heading"]:
        label(row["heading"], "heading", 512, 216 if c == "favor" else 277, age)
    if row["label"] and "/" not in row["label"]:
        label(row["label"], "name", 511, 319)
    word = bisect.bisect_right(SLOTS, i) - 1
    txt = WORDS[word]["word"]
    label(txt, "word", 531, 1450, i - SLOTS[word])
    report = dict(scene=c, labels=cap.report, heads=[list(b) for name, b in boxes])
    if getattr(s, "peg", None) is not None:
        report["peg"] = cam.project(s.peg).tolist()
    return im, report


def frame(i):
    a = FRAMES / f"{i:06}"
    im, r = draw(i)
    im.save(a.with_suffix(".part.png"), compress_level=1)
    a.with_suffix(".json").write_text(json.dumps(r))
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
        return preview([int(a * 0.48 + b * 0.52) for a, b in zip(START, START[1:])])
    assert [w["word"] for w in WORDS] == words(" ".join(l["text"] for l in LINES))
    stamp = FRAMES / "identity.txt"
    key = BIRD_STYLE + TIMING["sha256"]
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
