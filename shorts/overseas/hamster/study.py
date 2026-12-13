"""Render the model directly into each panel at its delivery scale."""

from props import *


def panel(mode, w, h, angle=0, up=0.16, span=0.46, center=(0, 0, 0.16), **args):
    s = Scene("study")
    s.sun = vec(-0.65, -0.95, 1.22)
    s.oval(
        (0, 0, -0.002),
        (0.127, 0.185, 0.002),
        s.mat("f1dfc5", width=0, lit=1),
        rz(angle),
        48,
    )
    if mode in ("bend", "run"):
        r = SMALL if mode == "bend" else BIG
        args["radius"] = r
        wheel(s, (0, 0, 0), r, front=False)
    if mode == "bite":
        bars(s, -0.169, 0.145, h=0.39, count=1)
    if mode == "burrow":
        for i in (-1, 1):
            pile(s, (i * 0.15, -0.12, -0.03), 0.115)
    if mode == "roll":
        dish(s, (0, 0, -0.055), 0.249, "sand")
    if mode == "eat":
        seed(s, (0, -0.161, 0.154))
    hamster(s, mode, yaw=pi + angle, t=0.048, **args)
    return s.render(
        Camera(center, (0, -1, up), span),
        w,
        h,
        ss=2,
        line=3.85 if w > 900 else 2.82 if w > 400 else 2.2,
    )


def board(name):
    im = Image.new("RGB", (1080, 1920), CREAM)
    d = ImageDraw.Draw(im)
    title(d, 56, 71, 26, "PAWS & PLANS", TEAL, "lm")
    title(d, 1024, 71, 26, "SYRIAN HAMSTER", TEAL, "rm")
    title(d, 52, 151, 76, name, align="lm")
    d.line((58, 224, 1022, 224), fill="#e9d8bc", width=3)
    return im, d


def studies():
    im, d = board("Turnaround")
    for i, (name, yaw, up) in enumerate(
        [
            ("Front", 0, 0.12),
            ("Side", pi / 2, 0.12),
            ("Back", pi, 0.12),
            ("Top", 0, 10000),
        ]
    ):
        x = 12 + i % 2 * 528
        y = 282 + i // 2 * 806
        im.paste(
            panel("walk", 528, 650, yaw, up, 0.5 if i == 1 else 0.391, (0, 0, 0.117)),
            (x, y),
        )
        title(d, x + 264, y + 674, 34, name, TEAL)
    im.save(LOOK / "hamster_turn.png")
    im, d = board("Expressions & motion")
    poses = [
        ("walk", "Walk", 1.19, {}),
        ("stand", "Stand", 0.27, {}),
        ("bite", "Nibble", 0, {}),
        ("dig", "Dig", 1.09, {}),
        ("burrow", "Burrow", 0.29, {}),
        ("freeze", "Freeze", -0.39, {}),
        ("bend", "Small wheel", pi / 2, {}),
        ("run", "Big wheel", pi / 2, {}),
        ("sleep", "Curl up", -0.53, {}),
        ("eat", "Full pouches", -0.16, dict(full=1)),
        ("roll", "Sand bath", 0.35, dict(roll=2.6)),
        ("groom", "Groom", -0.32, {}),
    ]
    for i, (mode, name, angle, kw) in enumerate(poses):
        x = 6 + i % 3 * 356
        y = 259 + i // 3 * 415
        im.paste(
            panel(
                mode,
                356,
                332,
                angle,
                (
                    0.55
                    if mode in ("sleep", "roll")
                    else 0.035 if mode in ("bend", "run") else 0.19
                ),
                0.58 if mode in ("bend", "run", "roll") else 0.48,
                (0, 0, 0.155 if i in (1, 2, 6, 7, 9, 11) else 0.114),
                **kw
            ),
            (x, y),
        )
        title(d, x + 178, y + 354, 28, name, TEAL)
    im.save(LOOK / "hamster_poses.png")
    im = Image.new("RGB", (1080, 1920), CREAM)
    for i in (0, 1):
        im.paste(
            panel(
                "stand",
                1080,
                960,
                0.11 if not i else -0.22,
                0.076,
                0.356 if not i else 0.4,
                (0, 0, 0.208),
                full=i,
            ),
            (0, 960 * i),
        )
    ImageDraw.Draw(im).line((48, 960, 1032, 960), width=3, fill="#e9d8bc")
    im.save(LOOK / "hamster_face.png")
    cp, d = board("Side by side")
    for i, img in enumerate([Image.open(WORK.parent / "lookdev/dog_face.png"), im]):
        x = 16 + i * 530
        title(d, x + 255, 299, 32, ["Corgi", "Syrian hamster"][i], TEAL)
        cp.paste(img.resize((516, 917), Image.Resampling.LANCZOS), (x, 365))
    s = Scene("study")
    dog(s, pose(), h=0.0038)
    cp.paste(
        s.render(
            Camera((0, 0.03, 0.28), (0.64, 1, 0.17), 0.76), 516, 564, ss=2, line=2.9
        ),
        (16, 1310),
    )
    cp.paste(panel("stand", 516, 564, -0.5), (546, 1310))
    cp.save(LOOK / "compare_ep1.png")
    out = Image.new("RGB", (1440, 640))
    for i, n in enumerate(
        ["hamster_face", "hamster_turn", "hamster_poses", "compare_ep1"]
    ):
        out.paste(Image.open(LOOK / (n + ".png")).resize((360, 640)), (i * 360, 0))
    out.save(LOOK / "studies.png")


if __name__ == "__main__":
    studies()
