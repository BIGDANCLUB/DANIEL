"""Japanese signs and the café's own tableware mark. All lettering is packed in the GLB."""

from finish import *


@lru_cache(None)
def font(size, face="Serif", weight="Bold"):
    return ImageFont.truetype(
        "/usr/share/fonts/opentype/noto/Noto" + face + "CJK-" + weight + ".ttc", int(size), index=0
    )


def label(d, x, y, s, size, fill, face="Serif", weight="Bold", stroke=0):
    ft = font(size, face, weight)
    a, b, e, f = d.textbbox((0, 0), s, font=ft)
    d.text((round(x - (a + e) / 2), round(y - (b + f) / 2)), s, fill, font=ft, stroke_width=stroke)


def badge(d, x, y, r, line, accent):
    def coords(points):
        return [(int(x + a * r), int(y + b * r)) for a, b in points]

    def path(points, c, t):
        d.line(coords(points), fill=c, width=max(1, round(r * t)), joint="curve")

    d.arc(coords([(0.06, -0.07), (0.68, 0.35)]), -113, 98, line, width=int(0.066 * r))
    d.pieslice(coords([(-0.55, -0.54), (0.42, 0.5)]), 0, 180, line)
    d.ellipse(coords([(-0.73, 0.50), (0.66, 0.6)]), fill=line)
    path([(-0.08, -0.17), (-0.04, -0.36), (0.13, -0.54)], accent, 0.05)
    for a, b, t in [(-0.247, -0.40, 2.26), (0.18, -0.57, 0.68)]:
        d.polygon(
            coords(
                [
                    (
                        a + 0.32 * cos(i) * cos(t) - 0.147 * sin(i) * sin(t) * abs(sin(i)),
                        b - 0.32 * cos(i) * sin(t) - 0.147 * sin(i) * cos(t) * abs(sin(i)),
                    )
                    for i in np.linspace(0, tau, 51)
                ]
            ),
            accent,
        )
    d.arc(coords([(-0.95, -0.95), (0.95, 0.95)]), -48, 235, line, width=max(1, int(0.029 * r)))


def sign(name, im, rough=0.62, grain=0, emit=None, al=False, metal=0):
    if grain:
        a = np.array(im, dtype="f")
        h, w = a.shape[:2]
        rng = np.random.default_rng(832)
        a[:, :, :3] += grain * (fb(rng, w, h, 1) + fb(rng, w, h, 17) * 0.45)[..., None]
        im = Image.fromarray(clip(a))
    key = image(name, im, 95, al)
    mat(name, rough=rough, diff=key, cut=0.465 if al else 0, cast=not al, em=emit, metal=metal, ao=0.32)


def card(name, size, bg, texts, frame=None, grain=0, emit=None):
    im = Image.new("RGB", size, bg)
    d = ImageDraw.Draw(im)
    if frame:
        d.rectangle((8, 8, size[0] - 9, size[1] - 9), outline=frame, width=4)
    for line in texts:
        label(d, *line)
    sign(name, im, grain=grain, emit=emit)


green = "#113e34"
gold = "#d3aa62"
cream = "#ffeacc"
dark = "#432c1e"
red = "#b53620"


def lettering():
    im = Image.new("RGB", (2048, 384), "#123c34")
    d = ImageDraw.Draw(im)
    for i, w in [(13, 4), (25, 2)]:
        d.rounded_rectangle((i, i, 2047 - i, 383 - i), 22, outline=gold, width=w)
    badge(d, 241, 193, 147, cream, gold)
    label(d, 627, 163, "喫 茶", 150, cream)
    label(d, 1308, 154, "葉 あ か り", 207, cream)
    label(d, 1126, 302, "H A A K A R I     •     C O F F E E    &    P U D D I N G", 44, gold)
    for x in (395, 1685):
        d.line((x, 302, x + 143, 302), gold, 3)
    sign("Fascia", im, 0.4, 3, "302413")
    im = Image.new("RGB", (1120, 800), "#fffdf3")
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((15, 15, 1104, 784), 32, outline=green, width=15)
    d.rounded_rectangle((36, 37, 1083, 218), 15, green)
    label(d, 560, 126, "Ｐ　お客様専用", 106, "#ffffff", "Sans")
    label(d, 560, 349, "駐車は", 168, "#19241f", "Sans", "Black")
    label(d, 548, 596, "１台１枠", 239, "#bc281a", "Sans", "Black")
    sign("Parking rule", im, 0.51, 2)
    im = Image.new("RGB", (840, 1190), "#202d2a")
    d = ImageDraw.Draw(im)
    for i in (20, 30):
        d.rounded_rectangle((i, i, 839 - i, 1189 - i), 28, outline="#e8d29f", width=2)
    label(d, 420, 117, "本 日 の お す す め", 55, "#dac590")
    label(d, 420, 256, "限定プリン", 148, "#fff9de")
    d.line((80, 367, 759, 367), "#e4b863", 4)
    d.ellipse((103, 716, 735, 864), "#dae4dc", "#f6fff6", width=10)
    d.ellipse((148, 717, 686, 826), "#9e4727", "#cfb488", width=7)
    d.polygon(((259, 577), (569, 577), (630, 757), (205, 757)), "#ffd47f")
    d.ellipse((205, 710, 630, 786), "#ffd47f")
    d.ellipse((255, 528, 574, 618), "#ae512d", "#ffca7c", width=6)
    d.line((272, 583, 274, 634, 291, 665, 303, 606, 336, 589), "#ae512d", 17)
    for x, y, r in [(400, 535, 52), (449, 525, 42), (357, 524, 34), (407, 496, 44)]:
        d.ellipse((x - r, y - r * 0.85, x + r, y + r * 0.85), "#ffffed")
    d.arc((429, 387, 557, 577), 191, 275, "#91c07f", 8)
    d.ellipse((364, 426, 459, 519), "#eb5546", "#fff1d8", width=5)
    d.ellipse((382, 445, 401, 459), "#fffde0")
    for i in (-1, 1):
        for j in range(3):
            d.line(
                (420 + i * (214 + 14 * j), 494 + j * 41, 420 + i * (255 + 20 * j), 453 + j * 62),
                "#eed584",
                6,
            )
    d.rounded_rectangle((63, 900, 775, 1110), 16, outline="#f7d07c", width=5)
    label(d, 423, 1005, "あと１個", 163, "#ffdc7e", "Sans", "Black")
    sign("Chalkboard", im, 0.89, 12)
    im = Image.new("RGB", (672, 960), "#fff3d4")
    d = ImageDraw.Draw(im)
    d.rectangle((15, 15, 656, 944), outline=green, width=9)
    badge(d, 336, 248, 191, green, "#94662f")
    label(d, 336, 557, "喫 茶", 99, green)
    label(d, 336, 737, "葉あかり", 133, green)
    label(d, 336, 867, "C O F F E E", 45, "#945127")
    sign("Blade", im, 0.42, 2, "6a542f")
    im = Image.new("RGBA", (1024, 512), (255, 242, 201, 0))
    d = ImageDraw.Draw(im)
    badge(d, 514, 150, 140, cream, gold)
    label(d, 512, 366, "喫茶 葉あかり", 125, cream)
    label(d, 512, 480, "H A A K A R I    •    C O F F E E", 40, cream)
    sign("Window foil", im, al=True, metal=0.12)
    card(
        "Door tag",
        (600, 310),
        green,
        [(300, 102, "O P E N", 104, cream), (300, 231, "営業中", 78, gold)],
        gold,
    )
    card(
        "Hours",
        (640, 420),
        "#fdf4de",
        [
            (320, 81, "営業時間", 62, green, "Sans"),
            (320, 197, "9:00 – 18:00", 79, dark),
            (320, 326, "水 曜 定 休", 48, green, "Sans"),
        ],
        green,
    )
    card(
        "Last one",
        (740, 414),
        "#fff6de",
        [(370, 113, "限定プリン", 104, dark), (370, 285, "あと１個", 118, red, "Sans", "Black")],
        dark,
        2,
    )
    card(
        "Sold out",
        (740, 414),
        "#fff6de",
        [(370, 110, "限定プリン", 97, dark), (370, 272, "完 売", 137, red, "Sans", "Black")],
        dark,
        2,
    )
    card(
        "Regular",
        (736, 375),
        "#fff7dc",
        [(368, 104, "昔ながらのプリン", 74, dark), (368, 257, "￥ ４８０", 84, green)],
        gold,
    )
    card(
        "Coffee",
        (736, 375),
        "#fff7dc",
        [(368, 104, "珈琲ゼリー", 84, dark), (368, 257, "￥ ５２０", 84, green)],
        gold,
    )
    card(
        "Counter rule",
        (896, 236),
        "#fffbed",
        [(448, 116, "駐車は１台１枠", 114, red, "Sans", "Black")],
        green,
    )
    card("Register", (640, 206), "#111b17", [(421, 98, "¥  0", 134, "#c0ffb9", "Sans")], emit="#70c688")
    card(
        "Menu",
        (960, 1152),
        "#252d29",
        [
            (480, 127, "–    M E N U    –", 76, cream),
            (480, 279, "自 家 焙 煎 珈 琲", 73, gold),
            *[
                (475, 431 + i * 116, s, 55, cream)
                for i, s in enumerate(
                    [
                        "ブレンド珈琲　   ５５０",
                        "カフェオレ　　  ６００",
                        "クリームソーダ   ６８０",
                        "たまごサンド      ７２０",
                        "厚切トースト      ４８０",
                    ]
                )
            ],
            (480, 1042, "季節のおすすめもどうぞ", 43, gold),
        ],
        gold,
        6,
    )
    card("Bakery", (1200, 216), "#673e2b", [(600, 104, "焼 き た て パ ン　　麦 の 庭", 70, cream)], gold)
    card("Flowers", (1200, 216), "#f6ede2", [(600, 106, "花と緑　みつば園芸", 97, green)], green)
    card(
        "Vending",
        (800, 156),
        "#bb2725",
        [(400, 75, "冷たい お飲みもの", 68, "#ffffff", "Sans")],
        emit="#392021",
    )
    card("Cash", (380, 176), "#112323", [(182, 89, "販売中", 87, "#ff7f4a", "Sans")], emit="#c43522")


def decor():
    # Three coordinated linocut-style landscape prints in the dining booths.
    for seed in range(3):
        im = Image.new("RGB", (640, 440), ["#f4dfb6", "#d0ddcf", "#f4d5bb"][seed])
        d = ImageDraw.Draw(im)
        r = Random(388 + seed)
        t = 182 + seed * 137
        d.ellipse((t - 67, 34, t + 67, 168), fill=["#c4653a", "#d39e47", "#de6556"][seed])
        for j in range(4):
            x, y = r.randint(52, 610), r.randint(25, 137)
            d.rounded_rectangle((x - 81, y, x + 41, y + 7), 4, "#fff5d8")
            d.rounded_rectangle((x - 21, y - 7, x + 25, y + 8), 7, "#fff5d8")
        for j in range(4):
            x = 48 + (seed * 157 + 213 * j) % 608
            y = 104 + j * 31
            peaks = [
                (i, y + 32 * cos(i / 92 + j * 3) + i * 0.06 + 6 * sin(i / 26) + r.uniform(-2, 3))
                for i in range(0, 641, 7)
            ]
            col = [
                ["#d7b88d", "#ac8f68", "#59746c", "#265354"],
                ["#a5aba3", "#818f8c", "#4c7568", "#35504d"],
                ["#d6997b", "#a76b5a", "#855046", "#453d46"],
            ][seed][j]
            d.polygon([*peaks, (646, 395), (-6, 394)], col)
            if j == 3:
                for i, h in peaks:
                    for a in range(2):
                        tx = i + r.uniform(-7, 7)
                        d.polygon([(tx - 6, h + 14), (tx, h - r.uniform(20, 47)), (tx + 6, h + 15)], col)
        d.rectangle((0, 279, 640, 445), fill=["#90afb1", "#adbdab", "#d3997a"][seed])
        for j in range(139):
            x, y = r.randint(-150, 683), r.randint(281, 441)
            d.rectangle(
                (x, y, x + r.uniform(2, 98), y + r.uniform(1, 3)),
                r.choice(["#ffedb6", "#dadaa3", "#597f79"]),
            )
        for j in range(6):
            x = r.randint(83, 519)
            y = r.randint(80, 119)
            d.line((x - 12, y - 4, x, y + 2, x + 9, y - 7), "#443628", 2)
        for x in [16, 44, 598, 634]:
            y = r.randint(139, 299)
            for k in range(8):
                l = 15 + 7 * k
                d.polygon(
                    [(x - l, y + 83), (x, y), (x + l, y + 83)], ["#163739", "#293d39", "#413337"][seed]
                )
                y += 28
        sign("Print" + str(seed), im, grain=7)
    for j, words in enumerate(["深 煎 り", "ブレンド", "中 煎 り", "モカ"]):
        card(
            "Bean" + str(j),
            (244, 128),
            "#e9dab6",
            [(122, 30, "HA AKARI", 21, green), (122, 81, words, 39, dark)],
            "#a69562",
        )
    card(
        "Caution",
        (352, 592),
        "#edf1dc",
        [
            (176, 96, "駐車場", 76, "#243933", "Sans"),
            (176, 258, "出入口", 74, red, "Sans", "Black"),
            (176, 469, "最徐行", 92, dark, "Sans"),
        ],
        green,
    )
    card(
        "Card menu",
        (384, 524),
        "#e9d9b9",
        [
            (192, 89, "M E N U", 49, dark),
            (192, 216, "喫 茶", 73, green),
            (192, 344, "葉あかり", 62, green),
            (192, 459, "C O F F E E", 28, dark),
        ],
        green,
    )
    card(
        "Pole",
        (256, 496),
        "#235570",
        [
            (128, 99, "本 町", 72, "#f4f8ed", "Sans"),
            (128, 219, "三丁目", 64, "#f4f8ed", "Sans"),
            (128, 376, "１７", 98, "#f4f8ed", "Sans"),
        ],
        "#e7ebd9",
    )
    for i, (text, bg, col) in enumerate(
        [
            ("珈琲", "#4d2a21", "#deb675"),
            ("果汁", "#be4426", "#fff0dc"),
            ("レモン", "#ffd558", "#353529"),
            ("お茶", "#3d7334", "#ffeed8"),
            ("天然水", "#316ba7", "#eceff1"),
            ("ミルク", "#fff2e3", "#583722"),
            ("緑茶", "#b2bf53", "#3c4b20"),
        ]
    ):
        im = Image.new("RGB", (168, 304), bg)
        d = ImageDraw.Draw(im)
        d.rectangle((0, 20, 167, 28), col)
        d.rectangle((0, 262, 167, 277), col)
        label(d, 84, 152, text, 49, col, "Sans")
        d.ellipse((57, 55, 111, 101), col)
        label(d, 84, 220, "D R I N K", 19, col, "Sans")
        sign("Drink" + str(i), im, rough=0.36, metal=0.23)
