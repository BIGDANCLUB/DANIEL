from house_bh import *
from multiprocessing import Pool

modes = [
    "Front",
    "Side",
    "Back",
    "Flight",
    "Calm",
    "Happy",
    "Surprised",
    "Angry",
    "Worried",
    "Sleepy",
    "Peek",
    "Grip",
    "Nest",
    "Portrait",
]
names = {"A": "Round", "B": "Big eyes", "C": "Winter fluff"}


def studio():
    sc = Scene("study")
    sc.sun = vec(-0.61, -1.2, 1.4)
    return sc


def panel(job):
    style, m = job
    s = studio()
    aim = (-0.035 if m == "Side" else 0, 0, 0.136)
    eye = (0, -1, 0.12)
    span = 0.46
    pose = {}
    if m in modes[4:10] + ["Portrait"]:
        aim = (0, -0.03, 0.19)
        span = 0.317
        pose = dict(
            mood={"Sleepy": "sleep", "Surprised": "surprise"}.get(m, m.lower()),
            tilt={"Worried": 0.21, "Happy": -0.13, "Sleepy": -0.16}.get(m, 0),
            nod=-0.14 if m == "Sleepy" else 0.075,
        )
    elif m == "Side":
        pose = dict(yaw=pi * 1.5, turn=-0.45)
    elif m == "Back":
        pose = dict(yaw=0.81)
    elif m == "Flight":
        pose = dict(yaw=pi + 0.62, fly=0.47, turn=-0.25, tuck=0.56)
        span = 0.573
    elif m in ("Peek", "Grip"):
        front(s, SMALL)
        s.box((0, 0.198, 0.5), (0.65, 0.01, 0.5), "47263a")
        if m == "Peek":
            pose = dict(
                p=(0, 0.046, Z - (0.19 if style == "A" else 0.178)),
                tilt=0.16,
                k=0.99 if style == "A" else 0.904,
                headonly=True,
            )
            aim = (0, 0, 0.48)
            eye = (0.17, -1, 0)
        else:
            pose = dict(
                p=(0, -0.057, Z - SMALL), yaw=pi + 0.25, turn=0.26, tilt=0.12, nod=0.16
            )
            aim = (0, -0.06, 0.496)
            eye = (0.8, -1, 0.14)
        span = 0.505
    elif m == "Nest":
        nest(s, (0, 0, 0), eggs=7)
        pose = dict(p=(0.015, 0.06, 0.046), tilt=-0.13, nod=0.15, puff=1)
        aim = (0, 0, 0.162)
        span = 0.55
        eye = (0.35, -1, 0.45)
    bird(s, style=style, **pose)
    return job, s.render(Camera(aim, eye, span), 480, 400, ss=2, line=2.7)


def make():
    with Pool(4) as pool:
        pics = dict(pool.map(panel, [(u, m) for u in names for m in modes]))
    a = Image.new("RGB", (1512, 1820), CREAM)
    d = ImageDraw.Draw(a)
    for i, (u, name) in enumerate(names.items()):
        x = 12 + 500 * i
        title(d, x + 240, 68, 44, u + "   /   " + name, TEAL)
        for j, m in enumerate(["Portrait", "Peek", "Grip", "Nest"]):
            a.paste(pics[u, m], (x, 141 + j * 421))
        if i:
            d.line((x - 10, 38, x - 10, 1792), "#e8d4b9", 3)
        b = Image.new("RGB", (1920, 1580), CREAM)
        c = ImageDraw.Draw(b)
        title(c, 50, 65, 46, u + "   /   " + name, align="lm")
        title(c, 1870, 65, 31, "PAWS & PLANS    /    BH–004", TEAL, "rm")
        for j, m in enumerate(modes[:12]):
            X = 480 * (j % 4)
            Y = 130 + 480 * (j // 4)
            b.paste(pics[u, m], (X, Y))
            title(c, X + 240, Y + 425, 29, m, TEAL)
        b.save(LOOK / f"{u}_sheet.png")
    a.save(LOOK / "candidates.png")
    s = studio()
    raccoon(s, (0.67, 0, 0), yaw=pi - 0.32, tilt=0.12)
    bird(s, (-0.86, 0, 0), yaw=pi + 0.37)
    bird(s, (-0.463, 0, 0), yaw=pi - 0.25, k=1.28, style="S")
    chick(s, (-0.12, 0, 0))
    a = Image.new("RGB", (1728, 1792), CREAM)
    d = ImageDraw.Draw(a)
    title(d, 864, 54, 45, "BH–004    /    The backyard cast", TEAL)
    a.paste(
        s.render(Camera((0, 0, 0.432), (0, -1, 0.11), 2.39), 1728, 710, 2, line=2.68),
        (0, 105),
    )
    for x, lab in zip(
        (218, 523, 790, 1304),
        ("Chickadee  " + BIRD_STYLE, "House sparrow", "Hatchling", "Raccoon"),
    ):
        title(d, x, 842, 28, lab)
    s = studio()
    with at(s, (-0.705, 0, 0), rz(-0.33)):
        house(s, BIG, 0, 0, clean=False, drain=False)
    with at(s, (0.56, 0, 0), rz(-0.54)):
        house(s, peg=0, plug=True)
        pole(s, 0)
    a.paste(
        s.render(
            Camera((0, 0.19, 0.434), (0.01, -1, 0.24), 2.39), 1728, 788, 2, line=2.8
        ),
        (0, 905),
    )
    for x, lab in [(430, "First box"), (1360, "Finished box")]:
        title(d, x, 1731, 32, lab, TEAL)
    a.save(LOOK / "cast.png")
    from pup import dog
    from dog import pose

    sys.path.append(str(HERE.parent / "hamster"))
    from pet import hamster

    s = studio()
    r = pose("sit")
    r.axes = (*r.axes[:2], rz(0.22) @ rx(0.08) @ ry(0.11))
    dog(s, r, (-0.65, 0, 0), pi, h=0.004)
    hamster(s, "stand", p=(0.65, 0, 0), yaw=pi - 0.19, t=0.048, style="A", scale=1.48)
    bird(s, (0, 0, 0), tilt=0.17, k=2, nod=0.07)
    for x in [-0.65, 0, 0.65]:
        s.oval((x, 0, 0), (0.198, 0.27, 0.002), s.mat("efdbc2", width=0, lit=1), n=44)
    a = Image.new("RGB", (2048, 864), CREAM)
    a.paste(
        s.render(Camera((0, 0, 0.298), (0, -1, 0.113), 2.07), 2048, 732, 2, line=3.8),
        (0, 79),
    )
    d = ImageDraw.Draw(a)
    title(d, 1024, 63, 42, "PAWS & PLANS", TEAL)
    for x, lab in zip(
        (382, 1024, 1666),
        ("DH–001    /    A", "BH–004    /    " + BIRD_STYLE, "HM–002    /    A"),
    ):
        title(d, x, 808, 28, lab)
    a.save(LOOK / "with_pets.png")


if __name__ == "__main__":
    make()
