# isort: split
from studio import (
    FILL,
    HIGH,
    LOOK,
    SIDE,
    Camera,
    at,
    background,
    bag,
    dishes,
    foreground,
    kitty,
    pi,
    room,
    scoop,
    tub,
    washer,
)

# isort: split
from PIL import Image, ImageDraw, ImageFont

from surface_check import prepare
from titles import FONT


def render(s, cam, w, h):
    prepare(s)
    return s.render(cam, w, h, 2, line=w * 0.00265)


def label(im, xy, txt):
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(str(FONT), 30)
    f.set_variation_by_axes([900])
    d.rounded_rectangle(
        (*xy, xy[0] + d.textlength(txt, font=f) + 32, xy[1] + 51), 14, "#284558"
    )
    d.text((xy[0] + 16, xy[1] + 25), txt, "#fff6dd", font=f, anchor="lm")


def cast():
    s = room()
    cam = Camera((0, 0.15, 0.272), (0, -1, 0.69), 1.87)
    washer(s)
    with at(s, (-0.495, -0.314, 0)):
        tub(s)
    with at(s, (0.115, -0.31, 0)):
        tub(s, True, 0.033)
    dishes(s, 0.451, -0.317)
    with at(s, (0.72, -0.35, 0)):
        scoop(s)
    with at(s, (-0.746, 0.243, 0)):
        bag(s, True)
    with at(s, (0.769, 0.245, 0)):
        bag(s)
    kitty(s, cam, 0.4, (0.356, 0.175, 0), pi, "sit")
    im = render(s, cam, 1600, 1510)
    label(im, (36, 34), "PAWS & PLANS    /    LB-007     •     THE CAST")
    im.save(LOOK / "cast.png")


def rooms():
    im = Image.new("RGB", (1200, 2080), "#fff1cd")
    for i, c in enumerate(["laundry", "corner"]):
        s = room()
        background(s, c)
        cam = Camera(
            (0.016, 0.158, 0.205) if not i else (0, 0.015, 0.106),
            (0.12, -1, 0.55 if not i else 0.62),
            1.25 if not i else 1.06,
        )
        foreground(s, cam, i)
        tub(s, not i, FILL if i else 0)
        if i:
            kitty(s, cam, 0.5, (0, 0, FILL), -2.19, "stand")
        im.paste(render(s, cam, 1200, 1030), (0, i * 1050))
        label(im, (30, 25 + i * 1050), ["LAUNDRY", "A QUIET CORNER"][i])
    im.save(LOOK / "rooms.png")


def moves():
    im = Image.new("RGB", (1460, 1810), "#fff0d8")
    for i, c in enumerate(
        ["DIG", "COVER", "ON THE RIM", "TURN AWAY", "SPRING", "PAUSE"]
    ):
        s = room()
        cam = Camera((0, -0.025, 0.16), (0.23, -1, 0.57), 0.864)
        background(s, "laundry" if i != 5 else "door")
        if i != 5:
            tub(s, clumps=6 if i == 2 else 0)
        pose = ["stand", "stand", "stand", "stand", "walk", "stand"][i]
        p = [
            (0, 0, FILL),
            (0, 0, FILL),
            (0, -0.243, HIGH),
            (0, 0, FILL),
            (0.01, -0.136, 0.191),
            (0.025, -0.06, 0),
        ][i]
        kw = [
            {"dig": 0.17, "nod": -0.36},
            {"dig": 0.73, "nod": -0.23},
            {"perch": True, "mood": "worried"},
            {"turn": -1.25, "tilt": 0.21, "mood": "worried"},
            {"phase": 0.68, "mood": "surprise"},
            {"hold": 1, "tilt": -0.23, "mood": "worried"},
        ][i]
        kitty(
            s, cam, 0.83, p, [SIDE, pi * 0.51, SIDE, SIDE, -2.4, -2.86][i], pose, **kw
        )
        if i <= 1:
            spray(s, 1 if not i else -1, 0.37)
        out = render(s, cam, 720, 590)
        label(out, (20, 20), c)
        im.paste(out, (i % 2 * 740, i // 2 * 610))
    im.save(LOOK / "moves.png")


def spray(s, sign, v):
    for i in range(27):
        f = (v + i * 0.167) % 1
        s.oval(
            (
                sign * (0.158 - f * (0.143 + 0.027 * (i % 4))),
                -sign * (0.049 + 0.016 * (i % 5)),
                FILL + 0.32 * f * (1 - f) * (0.58 + 0.1 * (i % 6)),
            ),
            (0.005, 0.004, 0.005),
            s.mat("fcca78" if i % 2 else "fff3c6", width=0.27),
            n=8,
        )


if __name__ == "__main__":
    cast()
    rooms()
    moves()
