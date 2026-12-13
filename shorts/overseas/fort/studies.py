"""Render the three casting sheets and production lighting tests."""

from PIL import Image
from PIL import ImageDraw
from kid import (
    Camera,
    Captions,
    KID_STYLE,
    Scene,
    W,
    at,
    kid,
    palette,
    pi,
    puppy,
    rx,
    ry,
    rz,
    vec,
)
from bedroom import hug, inside, new, outside, pretend, render
from sheets import title, CREAM, TEAL
from multiprocessing import Pool
from pet import hamster

LOOK = W / "look"


def study():
    s = Scene("study")
    s.sun = vec(0.6, 1.2, 1.5)
    return s


def portrait(arg):
    k, j = arg
    s = study()
    mood = ["smile", "smile", "smile", "grin", "wow", "oops", "fake", "tired", "sleep"][
        j
    ]
    R = (
        rz([0, 0.61, pi / 2, -0.08, 0, 0.17, 0, 0.1, -0.12][j])
        @ ry([0, 0, 0, -0.08, 0, 0.085, 0, 0.14, -0.24][j])
        @ rx(-0.12 * (j == 7))
    )
    kid(s, k, mood, R=R)
    return arg, s.render(
        Camera((0, 0, 0.021), (0, 1, 0.02), 0.677), 480, 435, line=2.65
    )


def sheets():
    with Pool(4) as pool:
        pics = dict(pool.map(portrait, [(k, j) for k in palette for j in range(9)]))
    for k in palette:
        im = Image.new("RGB", (1440, 1600), CREAM)
        d = ImageDraw.Draw(im)
        title(d, 46, 57, 47, "BF–003   /   " + k, align="lm")
        title(d, 1390, 57, 29, "PAWS & PLANS", TEAL, "rm")
        for j, label in enumerate(
            [
                "Front",
                "Three-quarter",
                "Profile",
                "Grin",
                "Surprise",
                "Oops",
                "Pretending",
                "Sleepy",
                "Fast asleep",
            ]
        ):
            x, y = j % 3 * 480, 109 + j // 3 * 491
            im.paste(pics[k, j], (x, y))
            title(d, x + 240, y + 461, 28, label, TEAL)
        im.save(LOOK / (k + "_sheet.png"))
    return pics


def pets():
    s = study()
    with at(s, (0, 0, 0.866)):
        kid(s, KID_STYLE, "grin", R=ry(-0.12))
    puppy(s, (0.604, 0, 0), 0.18, "sit", -0.21, 1.29, roll=-0.12)
    hamster(s, "stand", p=(-0.576, 0, 0), yaw=0.16, t=0.05, style="A", scale=1.85)
    for x, w in [(0, 0.232), (0.604, 0.245), (-0.576, 0.212)]:
        s.oval((x, 0, 0), (w, 0.29, 0.002), s.mat("efdbc2", width=0, lit=1), n=44)
    im = s.render(Camera((0, 0, 0.61), (0, 1, 0.092), 1.91), 1620, 1250, line=4.3)
    d = ImageDraw.Draw(im)
    title(d, 810, 69, 49, "PAWS & PLANS", TEAL)
    for x, label in [
        (298, "DH–001   /   A"),
        (810, "BF–003   /   " + KID_STYLE),
        (1299, "HM–002   /   A"),
    ]:
        title(d, x, 1190, 32, label)
    im.save(LOOK / "with_pets.png")


def tests():
    rows = []
    for j in range(3):
        for k in palette:
            s = new("glow" if j == 1 else "night")
            cam = [pretend, inside, hug][j](s, k, 0.65)
            rows.append(render(s, cam, 480, 464, 2))
    im = Image.new("RGB", (1452, 1930), CREAM)
    d = ImageDraw.Draw(im)
    for i, k in enumerate(palette):
        title(d, i * 486 + 240, 44, 46, k, TEAL)
        im.paste(
            Image.open(LOOK / (k + "_sheet.png")).crop((0, 109, 480, 544)),
            (i * 486, 80),
        )
        for j in range(3):
            im.paste(rows[3 * j + i], (i * 486, 520 + 470 * j))
    im.save(LOOK / "candidates.png")
    im = Image.new("RGB", (2160, 3840))
    for j, (heading, word) in enumerate(
        [
            ("BEDTIME", "blanket"),
            ("SECRET BASE", "game"),
            ("TOO BRIGHT", "glows"),
            ("LIGHTS OUT", "dark"),
        ]
    ):
        s = new("glow" if j == 1 else "night")
        cam = (
            inside(s, KID_STYLE, 0.74)
            if j == 1
            else outside(
                s,
                0.71,
                float(j != 0),
                float(j == 2),
                float(j == 3),
                0.86 if j == 3 else 0,
                j == 3,
            )
        )
        pic = render(s, cam)
        cap = Captions(pic)
        cap.label(heading, "heading", (520, 296))
        cap.label(word, xy=(540, 1500))
        im.paste(pic, (1080 * (j % 2), 1920 * (j // 2)))
    im.save(LOOK / "dark_test.png")


if __name__ == "__main__":
    sheets()
    pets()
    tests()
