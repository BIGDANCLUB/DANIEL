"""Production model studies. Keep all the comparison cameras locked."""

import sys
from math import pi, sin
from multiprocessing import Pool
from PIL import Image, ImageDraw
from look import Scene, Camera, WORK, HERE, rx, ry, rz, vec
from dog import pose
from pup import dog
from sheets import title, CREAM, TEAL
from house import House, build

sys.path.append(str(HERE.parent / "hamster"))
from pet import hamster

DEST = WORK.parent / "doghouse_look2"
DEST.mkdir(exist_ok=True)
names = {"A": "Round", "B": "Bright eyes", "C": "Fluffy"}
modes = [
    "Front",
    "Three-quarter",
    "Profile",
    "Above",
    "Neutral",
    "Happy",
    "Worried",
    "Surprised",
    "Sleepy",
    "Shivering",
    "Chin",
    "Nest",
    "Walk",
    "Back",
    "Sit",
    "Look up",
]


def panel(job):
    style, mode = job
    sc = Scene("study")
    sc.sun = vec(-0.61, -1.2, 1.4)
    r = pose(
        {
            "Walk": "walk",
            "Back": "walk",
            "Chin": "chin",
            "Nest": "curl",
            "Shivering": "shiver",
            "Sit": "sit",
        }.get(mode, "stand"),
        0.048,
    )
    angle = {
        "Three-quarter": 0.51,
        "Profile": pi / 2,
        "Walk": pi / 2,
        "Nest": 2.35,
        "Back": 2.36,
    }.get(mode, 0)
    turn = (
        -0.54
        if mode in ("Profile", "Walk")
        else -1.16 if mode == "Back" else 0.68 if mode == "Nest" else 0
    )
    if style == "NOW":
        turn = 0
    nod = {"Look up": 0.45, "Above": 0.75, "Nest": 0.76, "Shivering": 0.23}.get(
        mode, 0.05
    )
    roll = {"Happy": -0.12, "Worried": 0.14, "Sit": -0.10}.get(mode, 0)
    r.axes = (*r.axes[:2], r.axes[2] @ rz(turn) @ rx(nod) @ ry(roll))
    if mode in (
        "Neutral",
        "Worried",
        "Surprised",
        "Sleepy",
        "Nest",
        "Shivering",
        "Chin",
    ):
        r.tongue = r.mouth = 0
    if mode == "Worried":
        r.worried = True
        r.ears = ((0.68, 0.34), (0.70, 0.27))
    if mode == "Sleepy":
        r.blink = 1
        r.ears = ((0.57, 0.18), (0.61, 0.24))
    if mode == "Shivering":
        r.blink = 0.38
    root = vec(0, 0, 0)
    if mode in ("Chin", "Nest"):
        c = House(
            entry=0, flap=None, divider=0, cut=0.13 if mode == "Nest" else 1, roof=None
        )
        build(sc, c)
        root = vec(0, 0.3 if mode == "Chin" else 0.60, c.bed)
        if mode == "Chin":
            r.head[2] = 0.148
            for side in (-1, 1):
                r.paws[1, side][2] = 0.02
    head = dog(
        sc,
        r,
        root,
        pi + angle,
        h=0.0052,
        style=style,
        t=0.048,
        profile=sin(angle + turn) if mode != "Nest" else 0,
        happy=float(mode == "Happy"),
        surprise=float(mode == "Surprised"),
    )
    span, center, eye = 0.495, head + [0, 0, 0.051], (0, -1, 0.06)
    if mode == "Above":
        span, eye, center = 0.70, (0, -0.18, 1), head + [0, 0.05, 0]
    if mode == "Chin":
        span, eye = 0.603, (0, -1, 0.22)
    if mode == "Nest":
        span, eye, center = 0.745, (0, -0.55, 1), root + [0, 0, 0.15]
    if mode in ("Walk", "Back"):
        span, center, eye = 0.949, (0.035, 0, 0.29), (0, -1, 0.18)
    if mode == "Sit":
        span, center = 0.78, (0, 0, 0.30)
    if mode == "Shivering":
        span, center = 0.697, (0, 0, 0.256)
    return job, sc.render(Camera(center, eye, span), 440, 395, ss=2, line=2.38)


def make():
    styles = ["NOW", *names]
    compare = ["Front", "Chin", "Nest", "Shivering", "Walk"]
    with Pool(4) as pool:
        pics = dict(
            pool.imap(
                panel,
                [(s, m) for s in styles for m in (compare if s == "NOW" else modes)],
            )
        )
    canvas = Image.new("RGB", (1760, 2110), CREAM)
    d = ImageDraw.Draw(canvas)
    for i, s in enumerate(styles):
        x = i * 440
        title(d, x + 220, 55, 49, s, TEAL)
        for j, m in enumerate(compare):
            canvas.paste(pics[s, m], (x, 108 + 399 * j))
        if i:
            d.line((x, 18, x, 2098), fill="#ecd5b5", width=3)
    canvas.save(DEST / "candidates.png")
    for s, name in names.items():
        sheet = Image.new("RGB", (1760, 2000), CREAM)
        ink = ImageDraw.Draw(sheet)
        title(ink, 42, 66, 50, s + "   /   " + name, align="lm")
        title(ink, 1718, 66, 26, "PAWS & PLANS    /    DH–001", TEAL, "rm")
        for j, m in enumerate(modes):
            x = j % 4 * 440
            y = 146 + j // 4 * 457
            sheet.paste(pics[s, m], (x, y))
            title(ink, x + 220, y + 417, 29, m, TEAL)
        sheet.save(DEST / (s + "_sheet.png"))
    pair = Image.new("RGB", (1440, 864), CREAM)
    sc = Scene("study")
    sc.sun = vec(-0.61, -1.2, 1.4)
    r = pose("sit")
    r.axes = (*r.axes[:2], rz(0.22) @ rx(0.08) @ ry(0.11))
    dog(sc, r, (-0.295, 0, 0), pi, h=0.0037)
    hamster(sc, "stand", p=(0.309, 0, 0), yaw=pi - 0.19, t=0.048, style="A", scale=1.48)
    for x, w in [(-0.295, 0.198), (0.309, 0.166)]:
        sc.oval((x, 0, 0), (w, 0.27, 0.002), sc.mat("efdbc2", width=0, lit=1), n=44)
    pair.paste(
        sc.render(
            Camera((0, 0, 0.296), (0, -1, 0.113), 1.407), 1440, 732, ss=2, line=3.8
        ),
        (0, 79),
    )
    ink = ImageDraw.Draw(pair)
    title(ink, 720, 63, 42, "PAWS & PLANS", TEAL)
    for x, label in [(418, "DH–001    /    A"), (1038, "HM–002    /    A")]:
        title(ink, x, 806, 29, label)
    pair.save(DEST / "with_hamster.png")


if __name__ == "__main__":
    make()
