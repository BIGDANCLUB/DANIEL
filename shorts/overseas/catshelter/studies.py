from cat import CAT_STYLE, HERE, LOOK, cat

# isort: split
# The episode bootstrap above makes the shared rendering modules importable.
import sys
from multiprocessing import Pool

from birds import (
    CREAM,
    TEAL,
    Camera,
    Scene,
    at,
    bird,
    cos,
    pi,
    raccoon,
    rx,
    ry,
    rz,
    sin,
    title,
    vec,
)
from PIL import Image, ImageDraw

from shelter import BIG, PAL, RISE, bedding, binhouse, pallet

modes = [
    "Front",
    "Side",
    "Back",
    "Loaf",
    "Calm",
    "Happy",
    "Surprised",
    "Grumpy",
    "Worried",
    "Sleepy",
    "Stretch",
    "Wave",
    "Portrait",
    "Peek",
    "Curl",
    "Walk",
]
names = {"A": "Marmalade", "B": "Tuxedo", "C": "Silver fluff"}


def studio():
    s = Scene("study")
    s.sun = vec(-0.61, -1.2, 1.4)
    return s


def panel(job):
    style, m = job
    s = studio()
    aim = (0, 0, 0.136)
    eye = (0, -1, 0.105)
    span = 0.415
    pose = {"t": 0.32}
    if m in modes[4:10] + ["Portrait"]:
        aim = (0, 0, 0.197)
        span = 0.284
        pose.update(
            mood={"Sleepy": "sleep", "Surprised": "surprise", "Grumpy": "angry"}.get(
                m, m.lower()
            ),
            tilt={"Worried": 0.17, "Happy": -0.12, "Sleepy": -0.13}.get(m, 0),
        )
    if m in ["Side", "Walk", "Stretch"]:
        pose.update(
            yaw=pi * 1.5, pose="stretch" if m == "Stretch" else "walk", phase=0.51
        )
        aim = (-0.043, 0, 0.112)
        span = 0.56
        if m == "Walk":
            s = Scene("snow")
            s.box((0, 0, -0.007), (5, 5, 0.014), s.mat("f5faff", width=0))
            eye = (0, -1, 0.38)
            for j in range(15):
                s.oval(
                    (sin(11 * j) * 0.35, 0.17 + 0.12 * cos(j), 0),
                    (0.067, 0.05, 0.023),
                    s.mat("ffffff", width=0.36, group=9),
                )
    if m == "Back":
        pose.update(yaw=0.79, turn=0)
    if m == "Loaf":
        pose.update(yaw=pi + 0.66, pose="loaf")
        aim = (0, 0, 0.094)
    if m == "Wave":
        pose.update(pose="wave", tilt=0.135)
    if m == "Peek":
        with at(s, (0, 0, 0), rz(pi / 2)):
            binhouse(s, flap=None)
        pose.update(p=(0, -0.266, RISE), pose="enter", tilt=0.092)
        aim = (0, -0.35, 0.208)
        span = 0.368
    if m == "Curl":
        pose.update(p=(0, 0, 0.054), pose="curl")
        bedding(s, size=(0.23, 0.175, 0.077))
        eye = (0, -1, 0.67)
        aim = (0, 0, 0.113)
        span = 0.401
    cat(s, style=style, eye=eye, **pose)
    return job, s.render(Camera(aim, eye, span), 480, 400, 2, line=2.65)


def make():
    with Pool(4) as pool:
        pics = dict(pool.map(panel, [(u, m) for u in names for m in modes]))
    a = Image.new("RGB", (1512, 1820), CREAM)
    d = ImageDraw.Draw(a)
    for i, (u, name) in enumerate(names.items()):
        x = 12 + 500 * i
        title(d, x + 240, 68, 42, u + "   /   " + name, TEAL)
        for j, m in enumerate(["Portrait", "Peek", "Curl", "Walk"]):
            a.paste(pics[u, m], (x, 141 + j * 421))
        if i:
            d.line((x - 10, 38, x - 10, 1792), "#e8d4b9", 3)
        b = Image.new("RGB", (1920, 1580), CREAM)
        c = ImageDraw.Draw(b)
        title(c, 50, 65, 46, u + "   /   " + name, align="lm")
        title(c, 1870, 65, 31, "PAWS & PLANS    /    CS–005", TEAL, "rm")
        for j, m in enumerate(modes[:12]):
            X0 = 480 * (j % 4)
            Y0 = 130 + 480 * (j // 4)
            b.paste(pics[u, m], (X0, Y0))
            title(c, X0 + 240, Y0 + 425, 29, m, TEAL)
        b.save(LOOK / f"{u}_sheet.png")
    a.save(LOOK / "candidates.png")
    s = studio()
    raccoon(s, (0.495, 0, 0), yaw=pi - 0.25, k=0.42, tilt=0.13)
    cat(s, (-0.53, 0, 0), tilt=-0.09)
    cat(s, (-0.09, 0, 0), yaw=1.5 * pi, pose="enter")
    a = Image.new("RGB", (1800, 1360), CREAM)
    d = ImageDraw.Draw(a)
    title(d, 900, 57, 45, "CS–005    /    A winter visitor", TEAL)
    a.paste(
        s.render(Camera((0, 0, 0.188), (0, -1, 0.09), 1.7), 1776, 464, 2, line=3.3),
        (12, 112),
    )
    for x, lab in [
        (348, "Community cat   /   " + CAT_STYLE),
        (830, "Crouch"),
        (1415, "Raccoon"),
    ]:
        title(d, x, 596, 28, lab)
    s = studio()
    with at(s, (-0.447, 0, 0), rz(0.94)):
        binhouse(s, BIG, 0.014, inner=0, pack=0, bed=0)
    with at(s, (0.438, 0, 0), rz(0.24)):
        pallet(s)
        with at(s, (0, 0, PAL)):
            binhouse(s, cut=True, rope=1, flap=0.19)
            cat(s, (0.058, 0, 0.106), pose="curl")
    a.paste(
        s.render(Camera((0, 0, 0.255), (0, -1, 0.158), 1.897), 1800, 620, 2, line=3),
        (0, 652),
    )
    for x, lab in [(470, "The first cut"), (1320, "A room inside a room")]:
        title(d, x, 1294, 34, lab, TEAL)
    a.save(LOOK / "cast.png")
    from dog import pose
    from pup import dog

    sys.path.append(str(HERE.parent / "hamster"))
    from pet import hamster

    s = studio()
    r = pose("sit")
    r.axes = (*r.axes[:2], rz(0.22) @ rx(0.08) @ ry(0.11))
    dog(s, r, (-0.96, 0, 0), pi, h=0.004)
    hamster(s, "stand", p=(0.33, 0, 0), yaw=pi - 0.19, t=0.048, style="A", scale=1.48)
    cat(s, (-0.305, 0, 0), k=1.2, tilt=0.11)
    bird(s, (0.946, 0, 0), tilt=0.17, k=2, nod=0.07)
    for x in [-0.96, -0.305, 0.33, 0.946]:
        s.oval((x, 0, 0), (0.198, 0.27, 0.002), s.mat("efdbc2", width=0, lit=1), n=44)
    a = Image.new("RGB", (2048, 768), CREAM)
    a.paste(
        s.render(Camera((0, 0, 0.295), (0, -1, 0.113), 2.59), 2048, 595, 2, line=3.6),
        (0, 95),
    )
    d = ImageDraw.Draw(a)
    title(d, 1024, 63, 42, "PAWS & PLANS", TEAL)
    for x, lab in zip(
        (266, 783, 1285, 1771),
        (
            "DH–001    /    A",
            "CS–005    /    " + CAT_STYLE,
            "HM–002    /    A",
            "BH–004    /    A",
        ),
    ):
        title(d, x, 708, 28, lab)
    a.save(LOOK / "with_pets.png")


if __name__ == "__main__":
    make()
