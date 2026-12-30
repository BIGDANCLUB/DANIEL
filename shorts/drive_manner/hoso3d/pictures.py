"""Original pinboard pictures, clock face, daylight outside and equipment graphics."""

from common import Image, ImageDraw, Random, V, cos, font, ink, np, photo, pi, sin, sqrt, tau
from PIL import ImageFilter


def crayon(k):
    R = Random(18 + k)
    im = Image.new("RGB", (720, 540), "#fffdf0")
    d = ImageDraw.Draw(im)

    def stroke(path, c, w=14):
        pts = []
        for a, b in zip(path, path[1:]):
            for p in np.linspace(a, b, max(2, int(np.linalg.norm(V(a) - b) / 13)), endpoint=False):
                pts.append(tuple(p + [R.uniform(-3, 3), R.uniform(-3, 3)]))
        d.line(pts + [tuple(path[-1])], fill=c, width=w, joint="curve")

    def circle(x, y, r, c):
        for rr in np.arange(r, 0, -11):
            stroke([(x + rr * cos(a), y + rr * sin(a)) for a in np.linspace(0, tau, 32)], c, 16)

    def flower(x, y, c):
        stroke([(x + 9, y + 100), (x - 3, y + 60), (x, y)], "#73b839")
        for a in np.arange(5) * tau / 5:
            circle(x + 25 * sin(a), y + 25 * cos(a), 14, c)
        circle(x, y, 13, "#ffbe26")

    for i in range(210):
        x = R.randint(25, 695)
        stroke(
            [(x, 505), (x + R.randint(-15, 10), R.randint(399, 480))],
            R.choice(["#90c343", "#6cc07e", "#add649"]),
            11,
        )
    if k == 1:
        for i, c in enumerate(["#ff6055", "#ff9443", "#ffcb30", "#82ce5e", "#4db5de", "#7372b7"]):
            stroke(
                [
                    (360 + (282 - 24 * i) * cos(a), 378 - (272 - 24 * i) * sin(a))
                    for a in np.linspace(0, pi, 52)
                ],
                c,
                24,
            )
        for x in [104, 587]:
            for t in range(4):
                circle(x + 32 * t, 383 - 24 * sin(t), 34, "#aadff1")
        flower(335, 356, "#f0809b")
    elif k == 2:
        for i in range(12):
            a = tau * i / 12
            stroke(
                [(144 + 71 * sin(a), 122 + 71 * cos(a)), (144 + 102 * sin(a), 122 + 102 * cos(a))],
                "#ff732f",
                16,
            )
        circle(144, 122, 48, "#ffac2f")
        for i in range(3):
            circle(538 + 43 * i, 108 - 28 * sin(i * 1.8), 44, "#92daed")
        d.rectangle((276, 262, 535, 440), fill="#f8b542")
        d.polygon([(231, 262), (412, 134), (586, 265)], fill="#ed644b")
        d.rectangle((390, 334, 436, 437), fill="#97583f")
        for x in [336, 476]:
            d.rectangle((x - 30, 300, x + 30, 351), fill="#67c1cb")
            d.line((x, 300, x, 351), fill="white", width=6)
        for x in [110, 188, 610]:
            flower(x, 365, "#e75769")
    else:
        for x in [134, 350, 568]:
            flower(x, 300 + R.randint(-65, 40), R.choice(["#ff6670", "#e15e9f", "#fdb52c"]))
        for x in range(50, 650, 46):
            stroke([(x, 97), (x + R.randint(30, 60), 67)], "#81c3ed", 9)
    p = np.asarray(im).astype(float)
    speckle = np.random.default_rng(k).uniform(0, 1, p.shape[:2])
    p += (255 - p) * (speckle**7)[..., None]
    return Image.fromarray(p.astype("uint8"))


def plan():
    im = Image.new("RGB", (600, 724), "#fff8df")
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((14, 14, 586, 710), 28, outline="#71b9b1", width=7)
    d.text((300, 94), "きょうの よてい", font=font(66, "Black"), anchor="mm", fill="#316e6b")
    for j, col in enumerate(["#f6b74a", "#e46f55", "#398f8b"]):
        y = 234 + 170 * j
        d.rounded_rectangle((44, y - 67, 556, y + 67), 25, fill="#ffffff")
        d.ellipse((62, y - 49, 160, y + 49), fill=col)
        d.text((111, y - 4), str(j + 1), font=font(71, "Black"), anchor="mm", fill="white")
        if j == 0:
            d.polygon([(277, y - 43), (329, y - 43), (387, y + 48), (330, y + 48)], fill="#ffaf45")
            d.rectangle((244, y - 53, 297, y + 48), outline="#49a798", width=10)
            d.ellipse((422, y - 26, 491, y + 43), fill="#ee6751")
            d.arc((396, y - 38, 459, y + 46), -53, 49, fill="white", width=7)
        elif j == 1:
            d.arc((266, y - 49, 428, y + 49), 0, 180, fill="#ee7663", width=11)
            d.pieslice((271, y - 48, 423, y + 46), 0, 180, fill="#ff9871")
            for x in [308, 344, 382]:
                d.ellipse((x - 24, y - 37, x + 24, y + 1), fill="#fff2cf")
            d.ellipse((444, y - 47, 481, y), fill="#6bb1ad")
            d.line((462, y, 462, y + 45), fill="#6bb1ad", width=13)
        else:
            d.ellipse((264, y - 50, 361, y + 48), fill="#f5bb37")
            d.ellipse((299, y - 62, 377, y + 21), fill="white")
            for x, y0 in [(381, y + 21), (450, y - 21)]:
                d.polygon(
                    [
                        (
                            x + (32 if i % 2 == 0 else 14) * sin(i * pi / 5),
                            y0 - (32 if i % 2 == 0 else 14) * cos(i * pi / 5),
                        )
                        for i in range(10)
                    ],
                    fill="#73b9b0",
                )
    return im


def garden():
    R = Random(24)
    im = Image.new("RGB", (1152, 900), "#96d4f6")
    d = ImageDraw.Draw(im)
    for y in range(900):
        t = y / 900
        d.line((0, y, 1152, y), tuple(int(a + (b - a) * t) for a, b in zip((105, 185, 230), (247, 253, 236))))
    for x, y in [(210, 202), (801, 314), (1140, 80)]:
        for i in range(10):
            r = R.randint(29, 79)
            u = x + R.randint(-170, 170)
            d.ellipse((u - r, y - r * 2, u + r, y), fill="#f6fcff")
    for x in range(0, 1200, 321):
        y = R.randint(573, 720)
        d.rectangle((x, y, x + 300, 900), fill="#e7dccc")
        d.polygon([(x - 41, y), (x + 325, y), (x + 216, y - 94), (x + 48, y - 94)], fill="#7d929b")
        for i in [56, 192]:
            d.rectangle((x + i, y + 36, x + i + 68, y + 122), fill="#819ea4")
    for x, y, ra in [(290, 785, 200), (750, 746, 199), (1120, 570, 280), (-53, 649, 230), (923, 934, 252)]:
        for _ in range(450):
            a = R.random() * tau
            r = ra * sqrt(R.random())
            u, v = x + sin(a) * r, y + cos(a) * r
            s = R.randint(13, 51)
            d.ellipse(
                (u - s, v - s, u + s, v + s),
                fill=R.choice(["#86ac52", "#7aaa43", "#b6d762", "#84b44b", "#5c9754"]),
            )
    return im.filter(ImageFilter.GaussianBlur(11))


def pictures():
    for i in [1, 2, 3]:
        ink("Crayon " + str(i), crayon(i), rough=0.91)
    ink("Schedule", plan(), True)
    ink("Outside", garden(), em="f8ffff", glow=1.24)
    im = Image.new("RGB", (800, 800), "#fff9e8")
    d = ImageDraw.Draw(im)
    for j in range(60):
        a = j * tau / 60
        r = 352 if j % 5 else 329
        d.line(
            (400 + r * sin(a), 400 - r * cos(a), 400 + 370 * sin(a), 400 - 370 * cos(a)),
            width=5 if j % 5 else 14,
            fill="#845c43",
        )
        if j % 5 == 0:
            d.text(
                (400 + 264 * sin(a), 393 - 264 * cos(a)),
                str(j // 5 or 12),
                font=font(90, "Black"),
                anchor="mm",
                fill="#394744",
            )
    ink("Dial", im, True)
    im = Image.new("RGB", (768, 190), "#ce101b")
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 8, 760, 182), 26, outline="#ff6662", width=6)
    d.text((384, 88), "ON AIR", font=font(166, "Black"), anchor="mm", fill="#fffae4")
    ink("OnAir", im, True, em="ffdbbd", glow=1.15, rough=0.26, ao=0)
    a = np.random.default_rng(12).normal(76, 22, (384, 384))
    ink(
        "Acoustic foam",
        Image.fromarray(np.stack([a * 0.87, a * 0.92, a], 2).clip(0, 255).astype("uint8")),
        rough=0.92,
        tile=0.037,
    )
    a = np.random.default_rng(467).normal(0, 18, (512, 512))
    ink(
        "Cork",
        Image.fromarray((a[..., None] + [209, 150, 89]).clip(0, 255).astype("uint8")),
        tile=0.54,
        rough=0.91,
    )
    photo("Oak", "oak_wood_planks", 768, 1.56, 0.46)
    photo("Maple floor", "wooden_floor_02", 768, 2.74)
