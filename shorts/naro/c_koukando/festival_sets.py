"""体育館と証拠品。印刷面、照明、手で持つ物はすべて人形と同じ空間に置く。"""

from math import cos, pi, sin
from math import radians as rad
from random import Random

import sets
from chars import SPECS, box, link, puff
from make_sheet import lamp
from mathutils import Vector
from PIL import Image, ImageDraw

from committee import print_plane, table, text
from madoka import M
from parts.p05 import SHOW, WING
from school import Y


def beam(p, a, b, r, c):
    vec = Vector(b) - Vector(a)
    o = box(p, "棒", c, Vector(a) + vec / 2, (r, r, vec.length + 0.01), 0.15 * r)
    o.rotation_euler = vec.to_track_quat("Z", "Y").to_euler()
    return o


def star(d, x, y, r, c):
    d.polygon(
        [
            (x + sin(i * pi / 5) * r * k, y - cos(i * pi / 5) * r * k)
            for i in range(10)
            for k in [1 if i % 2 == 0 else 0.45]
        ],
        c,
    )


def hoop(p, x):
    box(p, "ボード", "fff8eb", (x, 5.12, 4.35), (2.53, 0.16, 1.65))
    for i in (-1, 1):
        box(p, "枠", "cb4c2c", (x + 0.53 * i, 5.01, 4.22), (0.075, 0.06, 0.82))
        box(p, "枠", "cb4c2c", (x, 5.01, 4.22 + 0.4 * i), (1.12, 0.06, 0.07))

    def point(j, bottom=False):
        a = j * pi / 8
        r = 0.305 if bottom else 0.462
        return x + r * cos(a), 4.55 + r * sin(a), 3.12 if bottom else 3.84

    for j in range(16):
        beam(p, point(j), point(j + 1), 0.078, "df4825")
        for k in (-2, 2):
            beam(p, point(j), point(j + k, True), 0.019, "fff9f3")


def gym(s):
    show = s.place == SHOW
    wing = s.place == WING
    root = link("体育館", None, (0, 0, 0))
    if wing:
        root.location.x = 5.36
    elif s.fx not in (
        "assembly",
        "claim",
        "stolen",
        "broken",
        "turnall",
        "gaze",
        "soar",
        "plunge",
    ):
        root.location.x = (
            -7.6
            if s.fx in ("accuse", "um", "call", "askname", "handup", "alone")
            else 6.43
        )
    for j in range(80 if s.fx in ("assembly", "turnall") else 30):
        box(
            root,
            "寄木",
            ("d79757", "c88342", "da985c", "e0a263")[j % 4],
            (0, 5 - j * 0.56, -0.035),
            (38, 0.552, 0.07),
            0.002,
        )
    for y in (-2, 1.45, 2.9):
        box(root, "白線", "fff1d9", (0, y, 0.004), (31, 0.064, 0.008), 0)
    for x in (-5.8, 5.8):
        box(root, "白線", "fff1d9", (x, -1, 0.005), (0.069, 12, 0.01), 0)
    box(root, "壁", "ffe6bb", (0, 6.24, 5), (38, 0.36, 11))
    for i in range(-18, 19):
        box(
            root,
            "羽目板",
            "a66041" if i % 2 else "b16a45",
            (i, 6, 1.47),
            (0.987, 0.16, 2.94),
        )
    for h in (2.9, 5.55, 8.25):
        box(root, "梁", "824738", (0, 5.8, h), (38, 0.25, 0.19))
    for side in (-1, 1):
        for j in range(6):
            x = side * (6.13 + 1.91 * j)
            box(
                root,
                "高窓",
                sets._daylight("a1c9f3" if show else "d1faff", 1.1 if show else 3),
                (x, 5.88, 6.93),
                (1.76, 0.17, 2.44),
            )
            box(root, "桟", "ba956e", (x, 5.72, 7.41), (1.8, 0.13, 0.063))
        hoop(root, side * 8.23)
        for j in range(4):
            box(
                root,
                "階段",
                "b1754e",
                (side * 5.48, 3.46 + j * 0.29, 0.14 + j * 0.125),
                (1.16, 0.32, 0.28 + j * 0.25),
            )
    box(root, "舞台", "a35b36", (0, 4.87, 0.56), (10.1, 3.1, 1.12))
    box(root, "舞台床", "eab774", (0, 4.87, 1.15), (10.23, 3.22, 0.1))
    box(root, "緞帳", "741b34", (0, 5.55, 4.7), (10.61, 0.25, 7.25))
    for j in range(-17, 18):
        x = 0.305 * j
        puff(
            root,
            "ひだ",
            "93203a" if abs(j) > 11 else "811936",
            (x, 5.21, 4.84),
            (0.394 if s.fx == "assembly" else 0.51, 0.87, 7.8),
            0.61 if s.fx == "assembly" else 0.21,
        )
        if abs(j) > 11:
            puff(root, "袖幕", "ae2035", (x, 3.68, 4.71), (0.55, 1.13, 7.51), 0.22)
            box(root, "飾り", "efad4a", (x, 3.11, 1.56), (0.32, 0.05, 0.12))
    if s.fx == "assembly":
        box(root, "幕板", "7d2437", (0, 3.12, 8.77), (10.9, 0.41, 0.63))
    box(root, "一文字幕", "8d1334", (0, 3.13, 7.83), (10.86, 0.38, 1.48))
    box(root, "金糸", "e4a23e", (0, 2.91, 7.1), (10.83, 0.08, 0.09))
    for j in range(-2, 3):
        puff(
            root,
            "舞台灯",
            sets._daylight("ffdc8f", 3),
            (j * 1.25, 3.16, 1.22),
            (0.45, 0.28, 0.2),
        )
    if wing:
        box(root, "袖の影", "372439", (-7, 3, 3), (3.1, 0.38, 7))
        lamp((-3, -3, 5), 310, 4, "af96ef")
    else:
        lamp(
            (-5, -2, 7),
            1240 if show else 2180,
            6,
            "a4beff" if show else "ffeac3",
            (0, 4, 2),
        )
        lamp((6, -1, 6), 741 if show else 1770, 5, "ffda9c", (0, 4, 2))
        lamp((0, 1, 6), 960 if show else 470, 3, "ffc67f", (0, 5, 2))


def page(cover=False, notes=False):
    im = Image.new("RGB", (640, 780), "#224780" if cover else "#fff9e3")
    d = ImageDraw.Draw(im)
    if cover:
        d.rounded_rectangle((24, 25, 615, 754), 25, outline="#eab979", width=8)
        for x, y, r in [
            (320, 347, 146),
            (144, 249, 39),
            (504, 443, 32),
            (440, 160, 23),
            (196, 507, 20),
        ]:
            star(d, x, y, r, "#ffe079")
        text(d, 320, 602, "星空のステージ", 63, "#fff6cb")
    elif notes:
        text(d, 320, 68, "企画メモ", 63, "#354578")
        for i, word in enumerate(
            [
                "①　体育館を暗くする",
                "②　天井に星をうつす",
                "③　音楽に合わせて",
                "　　星を動かす",
            ]
        ):
            y = 164 + 87 * i
            d.line((39, y + 34, 591, y + 34), "#98bfd3", 2)
            text(d, 320, y, word, 43, "#605363")
        d.arc((127, 482, 497, 811), 180, 360, "#354578", 6)
        for x in (174, 312, 443):
            d.line((320, 678, x, 574), "#e2ab35", 5)
            star(d, x, 569, 33, "#ffba23")
        d.rounded_rectangle((273, 666, 367, 719), 12, "#354578")
    else:
        text(d, 320, 59, "星空のステージ", 64, "#354578")
        d.rounded_rectangle((29, 118, 610, 452), 20, "#254880")
        d.arc((71, 178, 572, 685), 185, 355, "#c9e7ff", 5)
        rng = Random(34)
        for j in range(59):
            star(
                d,
                rng.randrange(55, 577),
                rng.randrange(141, 423),
                rng.choice([6, 10, 14, 25]),
                "#ffe782",
            )
        for i in range(5):
            y = 497 + i * 55
            d.line((39, y + 25, 591, y + 25), "#98bfd3", 2)
            for j in range(rng.randrange(8, 15)):
                x = 53 + j * 34
                d.line(
                    [(x + k * 5, y + rng.randrange(-15, 11)) for k in range(6)],
                    "#615666",
                    4,
                )
    return im


BOOK = {
    "sketch",
    "plan",
    "stars",
    "dream",
    "hug",
    "stiff",
    "mine",
    "curtain",
    "mask",
    "smiling",
    "schoolface",
    "forced",
    "grip",
    "pale",
    "innocent",
    "bond",
    "photo",
}


def notebook(parent, opened):
    book = link("企画ノート", parent, (0, 0, 0))
    for sg in [-1, 1] if opened else [0]:
        leaf = link("紙", book, (0, 0, 0))
        leaf.rotation_euler.z = rad(-sg * 9)
        x = 0.388 * sg
        box(leaf, "表紙", "163463", (x, 0, 0), (0.781, 0.095, 0.962), 0.026)
        box(leaf, "ページ", "fff1d9", (x, -0.051, 0), (0.76, 0.049, 0.932), 0.009)
        print_plane(leaf, page(not opened, sg == 1), (x, -0.078, 0), 0.754)
        for j in range(11 if sg >= 0 else 0):
            puff(
                leaf,
                "リング",
                "d5ad72",
                (x - 0.38, -0.032, 0.412 - 0.082 * j),
                (0.068, 0.16, 0.03),
            )
    return book


def broken():
    root = link("転倒した照明", None, (0, 0, 0))
    hub = (-1.1, 0, 0.21)
    for p in [(-2.4, -0.65, 0.09), (-2.34, 0.97, 0.09), (-2.15, -0.1, 1.02)]:
        beam(root, p, hub, 0.126, "424457")
        puff(root, "ゴム足", "19172b", p, (0.199, 0.188, 0.206))
    beam(root, hub, (0.54, 0, 0.23), 0.16, "27283a")
    beam(root, (0.54, 0, 0.23), (1.39, 0.08, 0.79), 0.122, "9295a1")
    for x in (-1.14, -0.32, 0.54):
        puff(root, "締め金", "535166", (x, 0, 0.226), (0.24, 0.249, 0.26))
    head = link("ライト", root, (1.64, 0, 0.738))
    head.rotation_euler = (rad(-10), rad(22), rad(34))
    box(head, "本体", "232438", (0, 0, 0), (1.04, 1.15, 1.06), 0.144)
    for j in range(5):
        box(head, "通気口", "505262", (0, 0.39 - 0.147 * j, 0.508), (0.78, 0.052, 0.06))
    for y, r, c in [
        (-0.56, 1.11, "414356"),
        (-0.623, 1, "15162a"),
        (-0.665, 0.82, "b4cbd6"),
        (-0.692, 0.65, "7892ac"),
    ]:
        puff(head, "レンズ", c, (0, y, 0), (r, 0.102, r), 1)
    for sg in (-1, 1):
        box(
            head, "遮光板", "26273d", (sg * 0.567, -0.866, 0), (0.055, 0.55, 0.88)
        ).rotation_euler.z = rad(16 * sg)
    return root


def props(f, actors):
    if f in BOOK:
        a = actors[M]
        a["book"] = notebook(a, False)
        if f == "grip":
            # 袖を本の外に出し、手のひらと指をノートの縁の座標に固定する。
            skin = SPECS[M]["skin"]
            for sg, side in [(1, "L"), (-1, "R")]:
                arm = a["arm." + side]
                for ob in arm.children:
                    if ob.name.startswith(("hand", "thumb")):
                        ob.hide_render = True
                hand = link(
                    "握る手", a["book"], (sg * 0.45, -0.082, -0.105 + 0.09 * sg)
                )
                a["palm" + side] = hand
                puff(
                    hand,
                    "手のひら",
                    skin,
                    (sg * 0.019, 0, 0),
                    (0.19, 0.221, 0.232),
                    0.62,
                )
                for j in range(3):
                    finger = puff(
                        hand,
                        "指",
                        skin,
                        (-sg * 0.063, -0.058, 0.061 - j * 0.063),
                        (0.202 - 0.013 * j, 0.099, 0.076),
                        0.71,
                    )
                    a[f"curl{side}{j}"] = finger
        if f == "photo":
            for i in (-1, 1):
                puff(
                    a,
                    "ピース",
                    SPECS[M]["skin"],
                    (0.794 + 0.073 * i, -0.67, 2.366),
                    (0.081, 0.108, 0.32),
                    0.86,
                    i * 19,
                )
    if f in ("pages", "written"):
        table(None, 0, 0, False)
        book = notebook(None, True)
        book.location = (0, 0, 1.65)
        book.rotation_euler.x = -pi / 2
    if f in ("broken", "price"):
        # 三脚と床を同じレイヤーで撮り、接地面に影を落とす。
        for j in range(27):
            box(
                None,
                "床板",
                ("bf7845", "ce8854", "c8824d")[j % 3],
                (0, 4 - j * 0.56, -0.04),
                (12, 0.554, 0.08),
                0.002,
            )
        box(None, "コート線", "ffefda", (0, 2, 0.005), (12, 0.065, 0.009), 0)
        broken()
    if f == "time":
        table(None, 0, 0, False)
        book = link("カギの記録", None, (0, 0, 1.61))
        book.rotation_euler.x = -pi / 2
        box(book, "背", "305953", (0, 0, 0), (2.88, 0.17, 1.61))
        art = Image.new("RGB", (1600, 840), "#fffbea")
        d = ImageDraw.Draw(art)
        text(d, 800, 128, "カギの記録", 115, "#224859")
        for j in (228, 367, 551, 686, 797):
            d.line((47, j, 1553, j), "#63899a", 5)
        d.rectangle((50, 371, 1550, 547), "#ffed95")
        text(d, 800, 458, "委員会室　17:02　返却", 123, "#273553")
        for j in range(10):
            d.ellipse((24, 48 + j * 78, 53, 77 + j * 78), "#195358")
        print_plane(book, art, (0, -0.093, 0), 2.78)
    if f == "clench":
        arm = actors[Y]["arm.L"]
        for j in range(4):
            tip = puff(
                arm,
                "指",
                "ffdbc1",
                (0.029, -0.093, -0.796 - 0.046 * j),
                (0.157, 0.069, 0.061),
            )
            actors["finger" + str(j)] = tip
