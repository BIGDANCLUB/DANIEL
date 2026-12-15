from bunny import (
    FRIEND_STYLE,
    LOOK,
    RABBIT_STYLE,
    STYLES,
    at,
    pi,
    rabbit,
    rx,
    ry,
    rz,
    vec,
)

# isort: split
# Import bunny first to add the shared rendering modules to the search path.

from multiprocessing import Pool

from birds import CREAM, TEAL, Camera, Scene, bird, title
from PIL import Image, ImageDraw

from home import hay, hide, hutch, litter, pen, rug
from surface_check import prepare

modes = [
    "Front",
    "Side",
    "Rear",
    "Stand",
    "Calm",
    "Happy",
    "Startled",
    "Scared",
    "Bored",
    "Sleepy",
    "Hay",
    "Flop",
    "Portrait",
]


def studio():
    s = Scene("study")
    s.sun = vec(-0.67, -1, 1.25)
    return s


def render(s, aim, eye, span, w, h, line=2.6):
    prepare(s)
    return s.render(Camera(aim, eye, span), w, h, 2, line=line)


def panel(job):
    style, m = job
    s = studio()
    tall = style != "A"
    z = 0.18 if tall else 0.125
    aim = (0, 0, z)
    eye = (0, -1, 0.12)
    span = 0.495 if tall else 0.39
    options = {"t": 0.3}
    portrait = m in modes[4:10] + ["Portrait"]
    if portrait:
        options.update(
            mood={"Sleepy": "sleep", "Scared": "worried", "Startled": "surprise"}.get(
                m, m.lower()
            ),
            tilt={"Happy": 0.12, "Scared": -0.14, "Sleepy": 0.12}.get(m, 0),
        )
        aim = (0, -0.08, 0.232 if tall else 0.17)
        span = 0.413 if tall else 0.33
    elif m == "Side":
        options.update(yaw=1.5 * pi)
    elif m == "Rear":
        options.update(yaw=0.67, turn=0)
    elif m == "Stand":
        options.update(rise=1, tilt=-0.07, yaw=pi + 0.39)
        aim = (0, 0, z + 0.054)
        span += 0.113
    elif m == "Hay":
        options.update(yaw=1.5 * pi, chew=1)
        hay(s, (0.233, 0, 0), 0.73)
        eye = (0, -1, 0.24)
        aim = (0.085, 0, 0.149)
        span = 0.59
    elif m == "Flop":
        options.update(yaw=1.5 * pi, flop=1, mood="sleep")
        eye = (0, -1, 0.58)
        aim = (0, 0, 0.069)
        span = 0.568
    if not portrait:
        s.oval(
            (0, 0, -0.001),
            (0.22 if m in ["Side", "Hay", "Flop"] else 0.118, 0.129, 0.001),
            s.mat("f1dfc3", width=0, lit=1),
            n=48,
        )
    rabbit(s, style=style, eye=eye, **options)
    return job, render(s, aim, eye, span, 500, 420)


def make():
    with Pool(4) as pool:
        pics = dict(pool.map(panel, [(u, m) for u in STYLES for m in modes]))
    a = Image.new("RGB", (1560, 1920), CREAM)
    d = ImageDraw.Draw(a)
    for j, (u, details) in enumerate(STYLES.items()):
        x = 10 + 520 * j
        name = u + "   /   " + details[-1]
        title(d, x + 250, 66, 44, name, TEAL)
        for k, m in enumerate(["Portrait", "Stand", "Hay", "Flop"]):
            a.paste(pics[u, m], (x, 123 + 445 * k))
        if j:
            d.line((x - 10, 32, x - 10, 1872), "#ead7ba", 3)
        b = Image.new("RGB", (2000, 1640), CREAM)
        e = ImageDraw.Draw(b)
        title(e, 57, 60, 46, name, align="lm")
        title(e, 1930, 60, 32, "PAWS & PLANS    /    RB–006", TEAL, "rm")
        for k, m in enumerate(modes[:12]):
            xx = 500 * (k % 4)
            yy = 136 + 492 * (k // 4)
            b.paste(pics[u, m], (xx, yy))
            title(e, xx + 250, yy + 447, 31, m, TEAL)
        b.save(LOOK / f"{u}_sheet.png")
    a.save(LOOK / "candidates.png")
    cast()
    pets()


def cast():
    a = Image.new("RGB", (1800, 1880), CREAM)
    d = ImageDraw.Draw(a)
    title(d, 900, 62, 45, "RB–006    /    A place for Pip", TEAL)
    s = studio()
    rabbit(s, (-0.63, 0, 0), yaw=pi + 0.28)
    rabbit(s, (-0.298, 0, 0), yaw=pi - 0.18, style=FRIEND_STYLE, tilt=0.08)
    with at(s, (0.36, 0, 0), rz(0.15)):
        hutch(s)
    a.paste(render(s, (0, 0, 0.188), (0, -1, 0.23), 1.94, 1800, 580, 3.5), (0, 115))
    for x, label in [
        (270, "Lead  /  " + RABBIT_STYLE),
        (605, "Friend  /  " + FRIEND_STYLE),
        (1256, "The wooden hutch"),
    ]:
        title(d, x, 698, 34, label)
    s = studio()
    pen(s)
    rug(s)
    hide(s, (-0.86, 0.51, 0))
    litter(s, (0.92, 0.52, 0))
    hay(s, (0.28, 0.49, 0))
    rabbit(s, (-0.198, -0.29, 0), yaw=pi + 0.28)
    rabbit(s, (0.118, -0.31, 0), yaw=pi - 0.37, style=FRIEND_STYLE)
    a.paste(
        render(s, (0, 0, 0.46), (0.17, -1, 0.73), 3.74, 1540, 1008, 2.4), (130, 774)
    )
    title(
        d,
        900,
        1820,
        35,
        "Living room    /    Two exits, fresh hay and a litter box",
        TEAL,
    )
    a.save(LOOK / "cast.png")


def pets():
    from cat import cat
    from dog import pose
    from pet import hamster
    from pup import dog

    s = studio()
    r = pose("sit")
    r.axes = (*r.axes[:2], rz(0.21) @ rx(0.08) @ ry(0.11))
    dog(s, r, (-1.12, 0, 0), pi, h=0.004)
    hamster(s, "stand", p=(-0.55, 0, 0), yaw=pi + 0.22, t=0.048, style="A", scale=1.51)
    bird(s, (0, 0, 0), tilt=0.12, k=2, nod=0.06)
    cat(s, (0.55, 0, 0), k=1.22, tilt=-0.08)
    rabbit(s, (1.1, 0, 0), yaw=pi - 0.37, k=0.82, tilt=0.094)
    for j in [-2, -1, 0, 1, 2]:
        s.oval(
            (j * 0.55, 0, 0),
            (0.184, 0.247, 0.002),
            s.mat("efdbc2", width=0, lit=1),
            n=40,
        )
    a = Image.new("RGB", (2200, 760), CREAM)
    a.paste(render(s, (0, 0, 0.303), (0, -1, 0.13), 2.841, 2200, 568, 3.3), (0, 102))
    d = ImageDraw.Draw(a)
    title(d, 1100, 64, 43, "PAWS & PLANS    /    The cast", TEAL)
    for j, l in enumerate(["DH–001", "HM–002", "BH–004", "CS–005", "RB–006"]):
        title(
            d,
            1100 + (j - 2) * 426,
            696,
            32,
            l + "   /   " + ("A" if j < 4 else RABBIT_STYLE),
        )
    a.save(LOOK / "with_pets.png")


if __name__ == "__main__":
    make()
