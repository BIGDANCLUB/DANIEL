"""Comparison panels rendered by the production rig and camera."""

import runpy
from props import *

DEST = WORK / "look2"
old = runpy.run_path(str(WORK.parent / "hamster_v3/v2/pet.py"))["hamster"]
names = {"A": "Round", "B": "Bright eyes", "C": "Fluffy"}


def picture(style, mood="normal", turn=0, mode="stand", w=440, h=400):
    s = Scene("study")
    s.sun = vec(-0.65, -0.95, 1.22)
    opts = dict(t=0.048, full=float(mood == "pouches"))
    if style != "NOW":
        opts.update(style=style, mood=mood)
        if style == "A" and mode == "stand" and turn == pi / 2:
            opts.update(turn=-0.61, profile_camera=0)
    span = 0.365 if not opts["full"] else 0.46
    if "profile_camera" in opts:
        span = 0.43
    up = 0.06
    z = 0.214
    if mode == "sleep":
        up = 0.46
        z = 0.106
        span = 0.48
        for i in (-1, 1):
            pile(s, (i * 0.159, -0.06, -0.049), 0.094)
    if mode == "run":
        span = 0.565
        z = 0.15
        opts["radius"] = BIG
        wheel(s, (0, 0, 0), BIG, front=False)
    if mode == "eat":
        z = 0.172
        up = 0.12
        seed(s, (0, -0.161, 0.154))
    (old if style == "NOW" else hamster)(s, mode, yaw=pi + turn, **opts)
    return s.render(Camera((0, 0, z), (0, -1, up), span), w, h, ss=2, line=2.45)


def make():
    dest = DEST
    im = Image.new("RGB", (1760, 1670), CREAM)
    d = ImageDraw.Draw(im)
    for col, style in enumerate(["NOW", *names]):
        x = col * 440
        title(d, x + 220, 59, 49, style, TEAL)
        for j, args in enumerate(
            [
                (),
                ("sleep", -0.68, "sleep"),
                ("happy", 1.39, "run"),
                ("pouches", -0.18, "eat"),
            ]
        ):
            im.paste(picture(style, *args, h=380), (x, 111 + 388 * j))
        if col:
            d.line((x, 25, x, 1645), fill="#ead7bc", width=3)
        im.save(dest / "candidates.png")
        if not col:
            continue
        sheet = Image.new("RGB", (1320, 1530), CREAM)
        ink = ImageDraw.Draw(sheet)
        title(ink, 44, 65, 52, style + "   /   " + names[style], align="lm")
        title(ink, 1270, 65, 24, "PAWS & PLANS     /     HM–002", TEAL, "rm")
        for j, l in enumerate(
            [
                "Front",
                "Three-quarter",
                "Profile",
                "Neutral",
                "Happy",
                "Worried",
                "Surprised",
                "Sleepy",
                "Full pouches",
            ]
        ):
            x, y = (j % 3) * 440, 132 + j // 3 * 460
            args = [
                (),
                ("normal", 0.77),
                ("normal", pi / 2),
                (),
                ("happy",),
                ("worried",),
                ("surprise",),
                ("sleep",),
                ("pouches",),
            ][j]
            sheet.paste(picture(style, *args), (x, y))
            title(ink, x + 220, y + 416, 29, l, TEAL)
        sheet.save(dest / (style + "_sheet.png"))


if __name__ == "__main__":
    make()
