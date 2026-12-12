"""Turnaround, pose sheet, facial studies and review-only reference comparison."""

from captions import FONT
from dog import dog, pose
from look import WORK, Camera, Scene, ry, vec
from PIL import Image, ImageDraw, ImageFont
from yard import bowl

CREAM = "#fef6e4"
INK = "#302439"
TEAL = "#087b76"


def title(draw, x, y, px, text, col=INK, align="mm", weight=900):
    font = ImageFont.truetype(str(FONT), px)
    font.set_variation_by_axes([weight])
    draw.text((x, y), text, font=font, fill=col, anchor=align)


def page(name, number):
    a = Image.new("RGB", (1080, 1920), CREAM)
    d = ImageDraw.Draw(a)
    title(d, 57, 71, 26, "PEMBROKE WELSH CORGI", TEAL, "lm", 850)
    title(d, 1020, 71, 26, f"{number:02}  /  03", TEAL, "rm")
    title(d, 53, 157, 82, name, INK, "lm")
    d.line((58, 229, 1022, 229), fill="#e9d8bc", width=3)
    return a


def panel(a, x, y, w, h, r, eye, span, center, quality, caption=None, prop=None):
    sc = Scene("study")
    sc.box((0, 0, -0.011), (8, 8, 0.022), sc.mat("fef6e4", width=0, group=50, lit=1))
    if w < 950:
        sc.oval(
            (0, 0.015, 0),
            (0.144, 0.306, 0.0004),
            sc.mat("f1e1c9", width=0, lit=1, cast=False),
            n=48,
        )
        for paw in r.paws.values():
            if paw[2] < 0.003:
                sc.oval(
                    paw + [0, 0.012, 0.0004],
                    (0.054, 0.076, 0.0004),
                    sc.mat("e7ceb4", width=0, lit=1, cast=False),
                    n=32,
                )
    if prop == "water":
        bowl(sc, (0, 0.459, 0), 0.86)
    if prop == "sill":
        sc.box(
            (0, 0.415, 0.009),
            (0.356, 0.131, 0.018),
            sc.mat("e39455", "c67645", 0.61, 62),
        )
    if eye[1] < 0:
        sc.sun = vec(0.66, -1.02, 1.37)
    if eye[0] > 0.91:
        sc.sun = vec(0.45, 0.758, 1.18)
    dog(sc, r, h=0.00295 if quality else 0.0045)
    cam = Camera(center, eye, span)
    im = sc.render(
        cam,
        w,
        h,
        ss=2 if quality else 1,
        line=3.75 if w > 900 else 2.9 if w > 400 else 2.26,
    )
    a.paste(im, (x, y))
    if caption:
        d = ImageDraw.Draw(a)
        title(
            d, x + w // 2, y + h + 14, 28 if w > 400 else 26, caption, TEAL, "mm", 830
        )


def sheets(quality):
    a = page("Turnaround", 1)
    for i, (name, eye, span) in enumerate(
        [
            ("Front", (0, 1, 0.061), 0.49),
            ("Side", (1, 0, 0.057), 0.95),
            ("Three-quarter", (0.86, 1, 0.22), 0.73),
            ("Back", (0, -1, 0.091), 0.47),
        ]
    ):
        panel(
            a,
            14 + 526 * (i % 2),
            255 + 812 * (i // 2),
            526,
            730,
            pose(),
            eye,
            span,
            (0, 0.041, 0.296),
            quality,
            name,
        )
    a.save(WORK / "dog_turn.png")
    a = page("Poses", 2)
    for i, (pose_name, caption, eye, span, z) in enumerate(
        [
            ("stand", "Stand", (0.65, 1, 0.22), 0.681, 0.293),
            ("walk", "Walk", (1, 0.12, 0.165), 0.913, 0.29),
            ("sit", "Sit", (-0.26, 1, 0.15), 0.508, 0.277),
            ("down", "Lie down", (0.62, 1, 0.33), 0.688, 0.20),
            ("curl", "Sleep", (0.69, -1, 1.47), 0.619, 0.132),
            ("chin", "Chin rest", (-0.45, 1, 0.21), 0.658, 0.17),
            ("look", "Look up", (1, 0.54, 0.16), 0.792, 0.29),
            ("shiver", "Shiver", (-0.56, 1, 0.30), 0.651, 0.254),
            ("drink", "Drink", (1, 0.16, 0.31), 0.976, 0.218),
        ]
    ):
        r = pose(pose_name, 0.021)
        if pose_name == "shiver":
            r.blink = 1
        panel(
            a,
            6 + 356 * (i % 3),
            255 + (i // 3) * 541,
            356,
            465,
            r,
            eye,
            span,
            (0, 0.113 if i == 8 else 0.044, z),
            quality,
            caption,
            {5: "sill", 8: "water"}.get(i),
        )
    a.save(WORK / "dog_poses.png")
    a = Image.new("RGB", (1080, 1920), CREAM)
    for i in range(2):
        r = pose()
        if i:
            r.blink = 1
            r.ears = ((0.57, 0.06), (0.34, 0.05))
            r.axes = (*r.axes[:2], ry(0.125))
            r.tongue = 0
            r.mouth = 0
        panel(
            a,
            0,
            i * 960,
            1080,
            960,
            r,
            (-0.18, 1, 0.064) if i else (0.109, 1, 0.082),
            0.48,
            r.head + [0, 0, 0.042],
            quality,
        )
    d = ImageDraw.Draw(a)
    d.line((48, 960, 1032, 960), width=3, fill="#e9d8bc")
    a.save(WORK / "dog_face.png")
    montage = Image.new("RGB", (1296, 768), CREAM)
    for i, n in enumerate(["turn", "poses", "face"]):
        montage.paste(
            Image.open(WORK / f"dog_{n}.png").resize(
                (432, 768), Image.Resampling.LANCZOS
            ),
            (432 * i, 0),
        )
    montage.save(WORK / "studies.png")


def compare():
    from render import KEYS

    a = Image.new("RGB", (1080, 1920), "#fcf4e3")
    d = ImageDraw.Draw(a)
    for x, word in [(283, "REFERENCE"), (797, "LOOK DEV")]:
        title(d, x, 51, 30, word, TEAL)
    # Only the central area of each source frame is shown. Exclude player UI.
    for row, (j, sec) in enumerate([(1, 8.5), (2, 12), (3, 85), (4, 101.5)]):
        ref = Image.open(WORK.parent / "ref/frames2" / f"{int(2*sec)+1:04}.jpg")
        ours = Image.open(WORK / (KEYS[j] + ".png"))
        for i, im in enumerate([ref, ours]):
            width = im.width
            top = int(
                width
                * (
                    [0.438, 0.432, 0.45, 0.462][row]
                    if i == 0
                    else [0.443, 0.446, 0.42, 0.424][row]
                )
            )
            if row == 3:
                top = int(width * 0.265)
            crop = im.crop(
                (0, top, width, top + int(width * (1.055 if row == 3 else 0.87)))
            )
            cw = 412 if row == 3 else 500
            a.paste(
                crop.resize((cw, 435), Image.Resampling.LANCZOS),
                (33 + 514 * i + (500 - cw) // 2, 86 + row * 456),
            )
    a.save(WORK / "compare.png")
    # One 9:16 overview. Downsample the finished frames, including their ink.
    board = Image.new("RGB", (1080, 1920), CREAM)
    for i, key in enumerate(["dog_turn", "dog_face", "dog_poses", *KEYS]):
        with Image.open(WORK / (key + ".png")) as im:
            board.paste(
                im.resize((360, 640), Image.Resampling.LANCZOS),
                ((i % 3) * 360, (i // 3) * 640),
            )
    board.save(WORK / "review.png")
    board.crop((0, 640, 1080, 1920)).save(WORK / "keys.png")


if __name__ == "__main__":
    import sys

    if "--compare" in sys.argv:
        compare()
    else:
        sheets("--quick" not in sys.argv)
