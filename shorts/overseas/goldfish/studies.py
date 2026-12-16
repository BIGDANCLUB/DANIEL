from studio import LOOK, W
from art import *
from fish import FISH_STYLE, STYLES
from birds import title, TEAL, CREAM, Scene, Camera, vec, bird, rz, rx, ry, at
from PIL import ImageDraw
from surface_check import prepare


def sheet(c, filename, labels):
    im = c.image()
    d = ImageDraw.Draw(im)
    for x, y, text, *rest in labels:
        title(d, x, y, rest[0] if rest else 32, text, TEAL if rest else "#493346")
    im.save(LOOK / (filename + ".png"))


def character():
    comp = Canvas(1800, 1800)
    labels = []
    for i, (s, (name, *_)) in enumerate(STYLES.items()):
        x = 300 + 600 * i
        labels.append((x, 70, s + "    /    " + name, 48))
        if i:
            comp.line([(x - 300, 45), (x - 300, 1750)], "ead7ba", 3)
        comp.fish(x + 8, 350, 519, style=s, t=0.24)
        for j, opts in enumerate(
            [
                dict(yaw=0),
                dict(pitch=0.34, gape=0.75, yaw=1.12),
                dict(fold=1, mood="sad", beat=0.1),
            ]
        ):
            y = 772 + j * 393
            comp.rect(x - 279, y - 176, 558, 355, 42, "97e1f4")
            bubble(comp, x - 216, y - 101, 19)
            bubble(comp, x - 190, y - 52, 10)
            if j == 1:
                for n in range(3):
                    crumb(comp, x + 159 + n * 29, y - 39 - n * 38, 11, n)
            if j == 2:
                gravel(comp, x, y + 124, 231)
            comp.fish(x - 26 * (j == 1), y + 9, 362 if j else 445, style=s, **opts)
        c = Canvas(2100, 1250)
        labs = [
            (357, 71, s + "    /    " + name, 52),
            (1771, 71, "PAWS & PLANS   •   GF–008", 36),
        ]
        for j, (txt, opts) in enumerate(
            [
                ("Profile", {}),
                ("Front", dict(yaw=0)),
                ("Three quarter", dict(yaw=0.46)),
                ("Above", dict(roll=pi / 2)),
                ("Calm", dict(yaw=1.13)),
                ("Happy", dict(mood="happy", pitch=0.12, yaw=0.19)),
                ("Surprised", dict(mood="surprise", yaw=0.26)),
                ("Downcast", dict(mood="sad", fold=0.94, yaw=0.33, pitch=-0.16)),
                ("Gulp", dict(pitch=0.46, gape=1, yaw=0.55)),
                ("Sleepy", dict(mood="sleep", fold=0.73, yaw=0.88)),
            ]
        ):
            x = 262 + (j % 4) * 525 if j < 4 else 175 + 350 * (j - 4)
            y = 371 if j < 4 else 892
            c.oval(x, y + 36, 224 if j < 4 else 163, 176 if j < 4 else 163, "daf1ea")
            c.fish(x, y + 25, 425 if j < 4 else 302, style=s, t=0.26, **opts)
            labs.append((x, y + 250, txt))
        sheet(c, s + "_sheet", labs)
    sheet(comp, "candidates", labels)


def water():
    c = Canvas(1920, 1520)
    labels = [(960, 66, "PAWS & PLANS    /    Water & glass", 43)]
    for j, n in enumerate(("Clear", "Cloudy", "Green tint")):
        x = 320 + j * 640
        c.push(x, 420, 0.655)
        aquarium(c, 0.36, j, inside=lambda c, y: c.fish(-4, 20, 327, t=0.24))
        c.pop()
        labels.append((x, 739, n))
    c.push(960, 1118, 0.803)
    aquarium(
        c,
        0.53,
        tank=True,
        filter=True,
        garden=True,
        inside=lambda c, y: c.fish(12, 13, 235, t=0.26, yaw=-1.34),
    )
    c.pop()
    sheet(c, "water", labels + [(960, 1480, "Wide tank   /   Clear water with filter")])
    c = Canvas(1920, 1510)
    labels = [
        (
            960,
            62,
            "GF–008    /    " + STYLES[FISH_STYLE][0] + " and the morning test",
            47,
        )
    ]
    c.fish(178, 333, 65)
    c.fish(374, 333, 130)
    for x, k in [(781, 0.435), (1420, 0.61)]:
        c.push(x, 584 - k * 365, k)
        aquarium(c, roomy=k > 0.5)
        c.pop()
    for x, n in [
        (178, "Then"),
        (374, "Now"),
        (781, "First bowl"),
        (1420, "Bigger bowl"),
    ]:
        labels.append((x, 651, n))
    c.push(617, 1048, 0.785)
    aquarium(c, tank=True, filter=True, garden=True)
    c.pop()
    labels.append((655, 1433, "Tank   /   Filter running"))
    bucket(c, 1579, 954, 0.96)
    filterunit(c, 1240, 834, 0.99)
    jar(c, 1311, 1297, 0.8, "drop")
    jar(c, 1494, 1297, 0.8)
    jug(c, 1701, 1273, 0.72)
    strip(c, 1870, 953, 0.7, 1)
    labels.append((1559, 1433, "Filter   /   Bucket   /   Supplies"))
    sheet(c, "cast", labels)


def pets():
    from cat import cat
    from dog import pose
    from pet import hamster
    from pup import dog
    from bunny import rabbit
    from fish import fish

    s = Scene("study")
    prepare(s)
    s.sun = vec(-0.67, -1, 1.12)
    r = pose("sit")
    r.axes = (*r.axes[:2], rz(0.21) @ rx(0.08) @ ry(0.11))
    dog(s, r, (-1.12, 0, 0), pi, h=0.004)
    hamster(s, "stand", p=(-0.55, 0, 0), yaw=pi + 0.22, t=0.048, style="A", scale=1.51)
    bird(s, (0, 0, 0), tilt=0.12, k=2, nod=0.06)
    cat(s, (0.55, 0, 0), k=1.22, tilt=-0.08)
    rabbit(s, (1.1, 0, 0), yaw=pi - 0.37, k=0.82, tilt=0.094, style="B")
    with at(s, (1.66, 0, 0.284), k=0.491):
        fish(s, yaw=-1.23, t=0.17, pitch=0.087)
    for j in range(-2, 4):
        s.oval(
            (j * 0.55, 0, 0),
            (0.184, 0.247, 0.002),
            s.mat("efdbc2", width=0, lit=1),
            n=40,
        )
    a = Image.new("RGB", (2640, 760), CREAM)
    a.paste(
        s.render(
            Camera((0.275, 0, 0.303), (0, -1, 0.13), 3.41), 2640, 568, 2, line=3.3
        ),
        (0, 102),
    )
    d = ImageDraw.Draw(a)
    title(d, 1320, 64, 43, "PAWS & PLANS    /    The cast", TEAL)
    for j, l in enumerate(["DH–001", "HM–002", "BH–004", "CS–005", "RB–006", "GF–008"]):
        title(
            d,
            1320 + (j - 2.5) * 426,
            696,
            32,
            l + "   /   " + ("AAAAB" + FISH_STYLE)[j],
        )
    a.save(LOOK / "with_pets.png")


if __name__ == "__main__":
    character()
    water()
    pets()
