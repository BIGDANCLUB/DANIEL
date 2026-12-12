"""MI-001 第2版。本編の声と字幕の時刻は voice/timing.json に従う。
SHARD=0/4 から 3/4 を並べて実行し、最後に RESUME=1 でまとめる。
例　python3 compose2.py /home/user/out/mi001v2/body.mp4
"""

import itertools
import json
import math
import os
import subprocess
import sys
import wave
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
MAM = os.path.join(HERE, "..", "..")
sys.path.insert(0, os.path.join(MAM, "..", "howto"))
sys.path.insert(0, MAM)
sys.path.insert(0, HERE)
import script as S

sys.path.insert(1, os.path.join(HERE, "..", "mi001"))

import hcompose as HC
import shop as SH

W, H = 1080, 1920
FPS = 30
SR = 44100
FONTS = os.path.join(MAM, "..", "fonts")
ST = "/home/user/frames/mi001v2/st"
CUT = os.path.join(MAM, "paper", "cut")
with open(os.path.join(HERE, "voice", "timing.json")) as timing_file:
    T = json.load(timing_file)
TOTAL = T["total"]
LINES = T["lines"]
ease = SH.ease

# 文ごとに、どの字幕で画を変えるかを決める。+ は同じ手元の拡大。
PLAN = [
    [(0, "page", 1), (3, "photo", "p1_pillow")],
    [(0, "photo", "p1_size"), (1, "close", "K2_w")],
    [(0, "temps", "K2_w")],
    [(0, "photo", "p1_usb")],
    [(0, "photo", "p1_timer"), (1, "room", "K2_w")],
    [(0, "page", 2), (3, "photo", "p2_product")],
    [(0, "room", "K3_w"), (1, "photo", "p2_glow")],
    [(0, "photo", "p2_fur"), (1, "close", "K3_w")],
    [(0, "photo", "p2_use"), (1, "close", "K4_w")],
    [(0, "room", "I3_c")],
    [(0, "page", 3), (3, "prop", 3)],
    [(0, "hand", "L5"), (1, "hand", "L5+")],
    [(0, "hand", "L6"), (1, "hand", "L6+")],
    [(0, "tablet", 3)],
    [(0, "room", "K6_w")],
    [(0, "page", 4), (3, "room", "K7_w"), (4, "hand", "L7")],
    [(0, "hand", "L7+")],
    [(0, "close", "K7_w"), (1, "hand", "L8")],
    [(0, "light", 4)],
    [(0, "room", "I6_c")],
    [(0, "page", 5), (3, "hand", "L9"), (4, "hand", "L9+")],
    [(0, "room", "K8_w"), (1, "ac", None)],
    [(0, "hand", "L9")],
    [(0, "dial", "L9+")],
    [(0, "room", "K9_w"), (1, "close", "K9_w")],
    [(0, "sum", None)],
    [(0, "sum", None)],
]
assert len(PLAN) == len(LINES)
assert SH.S is S  # shop.py で第2版の台本を使用


def build_shots():
    shots = []
    for line, plan in zip(LINES, PLAN):
        for k, kind, arg in plan:
            t = line["caps"][k]["t"] - (0.03 if k else 0)
            if shots and (kind, arg) == (shots[-1]["kind"], shots[-1]["arg"]):
                continue
            shots.append({"t0": t, "kind": kind, "arg": arg, "n": line.get("n")})
    for a, b in itertools.pairwise(shots):
        a["t1"] = b["t0"]
    shots[-1]["t1"] = TOTAL
    return shots


SHOTS = build_shots()


def shot_at(t):
    for i, s in enumerate(SHOTS):
        if s["t0"] <= t < s["t1"]:
            return i, s
    return len(SHOTS) - 1, SHOTS[-1]


# ---------- 画 ----------
_ST = {}


def grade(im):
    a = np.asarray(im).astype(np.float32) / 255
    a = a**0.82 * 1.02
    a = a * np.array([0.94, 1.0, 1.08], np.float32)
    m = a.mean(axis=2, keepdims=True)
    a = m + (a - m) * 0.9
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))


def still(name):
    if name not in _ST:
        d = os.path.join(ST, f"st_{name}")
        f = max(x for x in os.listdir(d) if x.startswith("f_"))
        _ST[name] = grade(
            Image.open(os.path.join(d, f)).convert("RGB").resize((W, H), Image.LANCZOS)
        )
    return _ST[name]


INK = (70, 43, 37)
CREAM = (255, 248, 227)
RED = (205, 65, 58)
YEL = (255, 225, 94)
CAP_SIZE = 100
# 商品のところは正式品名と品番（ユーザー指定）。台本の ITEMS から取る
NAMES = [""] + [it["name"] for it in S.ITEMS]
MODELS = [""] + [it.get("model", "") for it in S.ITEMS]


@lru_cache(None)
def cap_font(size):
    return ImageFont.truetype(os.path.join(FONTS, "MPLUSRounded1c-ExtraBold.ttf"), size)


def center(d, x, y, s, size, color=INK):
    d.text((x, y), s, anchor="mm", font=cap_font(size), fill=color)


def fit(d, x, y, s, size, maxw, color=INK):
    while cap_font(size).getlength(s) > maxw and size > 20:
        size -= 2
    center(d, x, y, s, size, color)


@lru_cache(None)
def topbar(n):
    band = Image.new("RGBA", (W, 204))
    d = ImageDraw.Draw(band)
    d.rounded_rectangle((50, 22, 1028, 189), 62, fill=(68, 37, 21, 74))
    d.rounded_rectangle((50, 10, 1028, 177), 62, fill=CREAM, outline=INK, width=5)
    d.rounded_rectangle((66, 25, 248, 162), 52, fill=RED)
    center(d, 157, 89, f"{n}/5", 75, "white")
    center(d, 630, 42, "布団から出れない時の便利グッズ", 31, RED)
    fit(d, 630, 100 if MODELS[n] else 112, NAMES[n], 62, 740)
    if MODELS[n]:
        center(d, 630, 147, f"品番 {MODELS[n]}", 34, (100, 94, 88))
    return band


# 2行になる文だけ、語のまとまりを指定する。読み上げの直前に表示。
BREAKS = {
    "バッテリーで動くから": 6,
    "4時間で勝手に切れるから": 4,
    "おなかぽかぽかポッケ": 3,
    "画面がちょうどいい所に": 3,
    "タブレットにも使える": 7,
    "対応するスマホなどに": 4,
    "エアコンや電気が動く": 5,
    "スマートスピーカーは": 4,
    "部屋をあっためておける": 3,
    "布団から出ずに使える": 4,
}
KEYWORDS = {
    "コンセントいらず",
    "スマホが使える",
    "はさむだけ",
    "手で持たなくていい",
    "目の前が大画面",
    "たった63グラム",
    "部屋をあっためておける",
    "どれがほしい？",
}


def cap_now(t):
    for line in reversed(LINES):
        if t >= line["start"]:
            return next(c["text"] for c in reversed(line["caps"]) if c["t"] <= t + 0.03)


@lru_cache(None)
def caption(s):
    k = BREAKS.get(s)
    rows = [s[:k], s[k:]] if k else [s]
    layer = Image.new("RGBA", (W, 260))
    d = ImageDraw.Draw(layer)
    for j, row in enumerate(rows):
        y = 123 + (2 * j - len(rows) + 1) * 58
        f = cap_font(CAP_SIZE)
        assert f.getlength(row) <= 980, row
        for dy, sw, col in [(7, 10, (48, 26, 25, 145)), (0, 8, (31, 23, 27))]:
            d.text(
                (W // 2, y + dy),
                row,
                anchor="mm",
                font=f,
                stroke_width=sw,
                stroke_fill=col,
                fill=YEL if s in KEYWORDS else "white",
            )
    return layer


@lru_cache(None)
def page(n):
    # ユーザー提供の画像だけを使用。値段の記載がない商品も写真はそのまま。
    im = Image.open(SH.page_file(n)).convert("RGBA")
    k = min(798 / im.width, 870 / im.height)
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    w, h = im.width + 64, im.height + 64
    mat = Image.new("RGBA", (w + 80, h + 100))
    d = ImageDraw.Draw(mat)
    d.rounded_rectangle((40, 64, w + 40, h + 64), 26, fill=(49, 27, 26, 118))
    mat = mat.filter(ImageFilter.GaussianBlur(15))
    d = ImageDraw.Draw(mat)
    d.rounded_rectangle(
        (40, 40, w + 40, h + 40), 26, fill="white", outline=INK, width=5
    )
    mat.alpha_composite(im, (72, 72))
    d.rectangle((w // 2 - 66, 19, w // 2 + 146, 66), fill=(236, 177, 103, 221))
    return mat


PHOTOS = os.path.join(HERE, "photos")     # ユーザーがくれた実際の商品写真（切り分け済み）


@lru_cache(None)
def photo(name, maxw=860, maxh=900):
    im = Image.open(os.path.join(PHOTOS, f"{name}.png")).convert("RGBA")
    k = min(maxw / im.width, maxh / im.height)
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    w, h = im.width + 40, im.height + 40
    mat = Image.new("RGBA", (w + 80, h + 100))
    d = ImageDraw.Draw(mat)
    d.rounded_rectangle((40, 64, w + 40, h + 64), 26, fill=(49, 27, 26, 118))
    mat = mat.filter(ImageFilter.GaussianBlur(15))
    d = ImageDraw.Draw(mat)
    d.rounded_rectangle((40, 40, w + 40, h + 40), 26, fill="white", outline=INK, width=5)
    mat.alpha_composite(im, (60, 60))
    d.rectangle((w // 2 - 66, 19, w // 2 + 146, 66), fill=(236, 177, 103, 221))
    return mat


def price(g, n):
    item = SH.ITEMS[n]
    if item["price"]:
        d = ImageDraw.Draw(g)
        d.rounded_rectangle(
            (153, 1518, 927, 1662), 34, fill=CREAM, outline=INK, width=4
        )
        center(d, 540, 1562, item["price"] + "（" + item["price_tag"] + "）", 59, RED)
        center(d, 540, 1625, "2026年12月10日時点", 37)


@lru_cache(None)
def product(n):
    if n in (1, 2):                          # 実際の商品写真
        return photo({1: "p1_pillow", 2: "p2_product"}[n])
    if n <= 3:
        im = SH.prop_for(n, 0.4)
        return im.rotate(90, expand=True) if n == 1 else im
    # グラスの青いレンズとハブの丸い目は、写真をそのまま見せる。
    return page(n)


def place(g, im, cx, cy, w, h):
    k = min(w / im.width, h / im.height)
    im = im.resize((round(k * im.width), round(k * im.height)), Image.BILINEAR)
    g.alpha_composite(im, (round(cx - im.width / 2), round(cy - im.height / 2)))


def label(g, x, y, s, color=RED, size=57):
    w = int(cap_font(size).getlength(s) / 2) + 36
    d = ImageDraw.Draw(g)
    d.rounded_rectangle(
        (x - w, y - 52, x + w, y + 52), 50, fill=color, outline=CREAM, width=6
    )
    center(d, x, y - 3, s, size, "white")


def draw_prop(g, n, kind, lt, u):
    if kind == "tablet":
        pr = product(3).copy()
        d = ImageDraw.Draw(pr)
        d.rectangle((0, 0, pr.width, 375), fill=(0, 0, 0, 0))
        d.rounded_rectangle(
            (472, 12, 1256, 487), 42, fill=(43, 42, 49), outline=CREAM, width=12
        )
        d.rounded_rectangle((508, 48, 1220, 451), 24, fill=(103, 163, 205))
        d.polygon([(812, 159), (812, 337), (959, 248)], fill="white")
    else:
        pr = product(n)
    scale = 0.96 + 0.04 * ease(min(1, lt / 0.24)) + 0.03 * u
    height = 690 if kind == "tablet" else 790
    place(
        g,
        pr,
        540,
        865 if n != 3 or kind == "tablet" else 825,
        940 * scale,
        height * scale,
    )
    if n <= 2 and kind != "timer":
        SH.heat_waves(g, 540, 715 if n == 2 else 805, lt)
    if kind == "tablet":
        label(g, 540, 405, "4.6〜13インチ")
    if kind == "timer":
        label(g, 540, 470, "4時間で自動オフ")
    if kind == "light":
        label(g, 540, 397, "約63g")


def draw_ac(g, lt):
    """部屋の壁の、紙のエアコン。ふきだし口が開き、あたたかい風。"""
    on = lt > 0.25
    x0, y0, w, h = 190, 560, 700, 210
    lay = Image.new("RGBA", g.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle(
        (x0 + 8, y0 + 14, x0 + w + 8, y0 + h + 14), 40, fill=(60, 40, 20, 80)
    )
    d.rounded_rectangle(
        (x0, y0, x0 + w, y0 + h),
        40,
        fill=(250, 250, 246, 255),
        outline=(*SH.INK, 255),
        width=5,
    )
    d.line((x0 + 30, y0 + 60, x0 + w - 30, y0 + 60), fill=(220, 218, 210, 255), width=4)
    op = min(1.0, max(0.0, (lt - 0.25) / 0.3))
    d.rounded_rectangle(
        (x0 + 40, y0 + h - 60, x0 + w - 40, y0 + h - 60 + int(14 + 30 * op)),
        12,
        fill=(70, 74, 82, 255),
    )
    d.ellipse(
        (x0 + w - 80, y0 + 90, x0 + w - 60, y0 + 110),
        fill=(120, 230, 140, 255) if on else (150, 150, 150, 255),
    )
    if on:
        for j in range(4):
            ph = (lt * 1.2 + j / 4) % 1
            yy = y0 + h + 10 + ph * 300
            a = int(220 * math.sin(ph * math.pi))
            pts = [
                (x0 + 120 + j * 150 + 18 * math.sin(i / 3 + lt * 5), yy + i * 8)
                for i in range(12)
            ]
            d.line(pts, fill=(245, 103, 39, a), width=15)
    g.alpha_composite(lay)


# 手元は、下端の切り口を手前の紙ぶとんに差し込む。座標は絵の幅に対する比率。
# (画の幅, 注目する位置 x, y, 画面上の高さ)
VIEWS = {
    "L1": (1330, 0.51, 0.43, 960),
    "L1+": (1780, 0.53, 0.43, 960),
    "L2": (1120, 0.50, 0.53, 850),
    "L2+": (1670, 0.72, 0.73, 947),
    "L3": (1180, 0.5, 0.56, 880),
    "L3+": (1770, 0.39, 0.47, 834),
    "L4": (1210, 0.5, 0.46, 825),
    "L4+": (1740, 0.5, 0.423, 816),
    "L5": (1500, 0.51, 0.52, 855),
    "L5+": (1970, 0.52, 0.55, 807),
    "L6": (1090, 0.50, 0.49, 895),
    "L6+": (1460, 0.41, 0.35, 746),
    "L7": (1100, 0.5, 0.51, 858),
    "L7+": (1370, 0.60, 0.62, 937),
    "L8": (1090, 0.5, 0.44, 870),
    "L9": (1150, 0.5, 0.49, 860),
    "L9+": (1740, 0.65, 0.47, 845),
}


@lru_cache(None)
def hand_image(key):
    im = Image.open(os.path.join(CUT, key + ".png")).convert("RGBA")
    # 紙のふちと落ち影。元の切り抜きは変えない。
    alpha = im.getchannel("A")
    rim = alpha.filter(ImageFilter.MaxFilter(13))
    layer = Image.new("RGBA", im.size, (78, 47, 37, 0))
    layer.putalpha(rim.filter(ImageFilter.GaussianBlur(12)).point(lambda p: p * 0.58))
    layer.paste(INK, (0, 0, *im.size), rim.filter(ImageFilter.MaxFilter(5)))
    layer.paste(CREAM, (0, 0, *im.size), rim)
    layer.alpha_composite(im)
    return layer.convert("RGBa")


@lru_cache(None)
def quilt(cable):
    # 既存のかけぶとんの丸い上辺を手前に重ねる。
    im = still("none_w").crop((0, 1350, W, 1755)).resize((W, 550)).convert("RGBA")
    a = Image.new("L", im.size)
    edge = [
        (x, int(42 + (18 if cable else 95) * ((x - 510) / 570) ** 2)) for x in range(W)
    ]
    ImageDraw.Draw(a).polygon(edge + [(W, 550), (0, 550)], fill=255)
    im.putalpha(a)
    ImageDraw.Draw(im).line(edge, fill=INK, width=7)
    return im


def draw_hand(g, key, kind, lt, u):
    im = hand_image(key.rstrip("+"))
    w, fx, fy, y = VIEWS[key]
    w *= 1 + (0.11 if key == "L8" else 0.042) * u
    x0 = min(0, max(W - w, 540 - fx * w))
    y0 = y - fy * w
    height = w * im.height / im.width
    cable = key.startswith(("L2", "L7"))
    if cable:
        # 電池の下端とスマホにつながる線を、ふとんのふちより上に出す。
        y0 = 1436 - height
    elif not key.startswith("L5"):
        y0 = max(y0, 1540 - height)
    if key.startswith("L5"):
        y0 = min(0, y0)
    k = w / im.width
    box = (-x0 / k, -y0 / k, (W - x0) / k, (H - y0) / k)
    g.alpha_composite(
        im.transform((W, H), Image.EXTENT, box, Image.BILINEAR).convert("RGBA")
    )
    g.alpha_composite(quilt(cable), (0, 1370))
    if key.startswith("L1"):
        for i, s in enumerate(("32℃", "36℃", "42℃")):
            if key.endswith("+") or lt >= i * 0.28:
                label(g, 262 + 278 * i, 467, s, [(174, 96, 44), (199, 89, 42), RED][i])
    if key == "L3+":
        # 留めるボタンのまわりに短い線を出す。
        x, y = x0 + 0.238 * w, y0 + 0.466 * w
        if 0.03 < lt < 0.55:
            for i in range(3):
                a = -2.25 + 0.68 * i
                ImageDraw.Draw(g).line(
                    [
                        (x + math.cos(a) * r, y + math.sin(a) * r)
                        for r in (66, 88 + 38 * math.sin(lt * 6))
                    ],
                    fill=RED,
                    width=11,
                )
    if kind == "dial":
        # 写真のダイヤルの外を目印が動く。表示は設定温度の例。
        x, y = x0 + 0.641 * w, y0 + 0.551 * w
        r = 0.092 * w
        angle = 147 + 145 * ease(u)
        d = ImageDraw.Draw(g)
        d.arc((x - r, y - r, x + r, y + r), 131, angle, fill=YEL, width=13)
        label(g, 290, 517, f"{18 + round(4 * ease(u))}℃")


@lru_cache(None)
def choices():
    bar = Image.new("RGBA", (W, 350))
    d = ImageDraw.Draw(bar)
    for i in range(1, 6):
        name = MODELS[i] or NAMES[i]
        x = 124 + (i - 1) * 208
        d.rounded_rectangle(
            (x - 99, 44, x + 99, 317), 28, fill=CREAM, outline=INK, width=4
        )
        place(bar, product(i), x, 166, 190, 164)
        d.ellipse((x - 39, 6, x + 39, 84), fill=RED, outline=CREAM, width=4)
        center(d, x, 42, str(i), 50, "white")
        fit(d, x, 273, name, 40, 186)
    return bar


def camera(im, z, cx=0.5, cy=0.5):
    x, y = W * cx * (1 - 1 / z), H * cy * (1 - 1 / z)
    return im.transform(
        (W, H), Image.EXTENT, (x, y, x + W / z, y + H / z), Image.BILINEAR
    ).convert("RGBA")


@lru_cache(None)
def backdrop():
    return still("none_w").filter(ImageFilter.GaussianBlur(10))


def frame(t):
    _, s = shot_at(t)
    lt = t - s["t0"]
    u = min(1, lt / (s["t1"] - s["t0"]))
    kind, arg, n = s["kind"], s["arg"], s["n"]
    if kind in ("room", "close"):
        z = 1.38 if kind == "close" else 1.04
        g = camera(still(arg), z + 0.055 * u, cy=0.69)
    elif kind == "page":
        g = backdrop().convert("RGBA")
        card = page(n)
        g.alpha_composite(
            card,
            (
                (W - card.width) // 2,
                785 - card.height // 2 + round(24 * (1 - ease(min(1, lt / 0.2)))),
            ),
        )
        price(g, n)
    elif kind == "photo":
        g = backdrop().convert("RGBA")
        card = photo(arg)
        sc = 0.97 + 0.03 * ease(min(1, lt / 0.2)) + 0.04 * u
        card = card.resize((round(card.width * sc), round(card.height * sc)), Image.BILINEAR)
        g.alpha_composite(card, ((W - card.width) // 2, 790 - card.height // 2))
    elif kind == "temps":                     # ふとんの中で抱き枕＋温度の札（約32・36・42℃）
        g = camera(still(arg), 1.04 + 0.055 * u, cy=0.69)
        for i, (s_, col) in enumerate(zip(("32℃", "36℃", "42℃"), [(174, 96, 44), (199, 89, 42), RED])):
            if lt > 0.12 + 0.18 * i:
                label(g, 262 + 278 * i, 470, s_, col)
    elif kind in ("hand", "dial"):
        g = still("none_w").convert("RGBA")
        draw_hand(g, arg, kind, lt, u)
    elif kind == "ac":
        g = camera(still("none_r"), 1.1 + 0.04 * u)
        draw_ac(g, lt)
    elif kind == "sum":
        g = camera(still("I9_w"), 1 + 0.04 * u)
        g.alpha_composite(choices(), (0, 110))
    else:
        g = camera(still("none_d"), 1.03 + 0.03 * u)
        draw_prop(g, arg, kind, lt, u)
    if n:
        g.alpha_composite(topbar(n), (0, 105))
    cap_y = 1392 if kind in ("hand", "dial") else 1258
    if kind == "hand" and arg.startswith(("L2", "L7")):
        cap_y = 1435
    g.alpha_composite(caption(cap_now(t)), (0, cap_y))
    return g.convert("RGB")


def render(tmp):
    os.makedirs(tmp, exist_ok=True)
    nfr = round(TOTAL * FPS)
    sh = os.environ.get("SHARD")
    for i in range(nfr):
        p = os.path.join(tmp, f"c_{i:05d}.jpg")
        if os.environ.get("RESUME") and os.path.exists(p):
            continue
        if sh and i % int(sh.split("/")[1]) != int(sh.split("/")[0]):
            continue
        frame(i / FPS).save(p, quality=92)
    return nfr


def music(n):
    """小さな鍵盤の和音。声の合間にも強い音を置かない。"""
    out = np.zeros(n)
    beat = 0.5
    chords = [(48, 64, 67, 71), (45, 60, 64, 67), (41, 60, 64, 69), (43, 59, 62, 69)]
    t = np.arange(SR) / SR
    for j in range(math.ceil(TOTAL / beat)):
        chord = chords[(j // 4) % len(chords)]
        for i in [(0, 1, 2), (3,), (0, 2), (1,)][j % 4]:
            a = round(j * beat * SR)
            p = 2 * math.pi * 440 * 2 ** ((chord[i] - 69) / 12) * t
            tone = (
                (np.sin(p) + 0.21 * np.sin(2 * p) + 0.06 * np.sin(3 * p))
                * (1 - np.exp(-100 * t))
                * np.exp(-5 * t)
            )
            out[a : a + SR] += tone[: n - a] * (0.036 if i else 0.049)
    out[-SR:] *= np.linspace(1, 0, SR)
    return out


def mix():
    n = int(TOTAL * SR)
    voice = np.zeros(n)
    for L in LINES:
        x = HC.read_wav(L["wav"])
        a = int(L["start"] * SR)
        m = min(n - a, len(x))
        voice[a : a + m] += x[:m]
    out = HC.limiter(voice + music(n))
    return HC.loudness_to(out, -14.0)


def main(out):
    tmp = out + "_frames"
    nfr = render(tmp)
    if os.environ.get("SHARD"):
        return
    a = mix()
    wp = out + ".wav"
    with wave.open(wp, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(a, -1, 1) * 32767).astype(np.int16).tobytes())
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-loglevel",
            "error",
            "-framerate",
            str(FPS),
            "-i",
            os.path.join(tmp, "c_%05d.jpg"),
            "-i",
            wp,
            "-frames:v",
            str(nfr),
            "-c:v",
            "libx264",
            "-preset",
            "veryfast",
            "-crf",
            "17",
            "-maxrate",
            "7M",
            "-bufsize",
            "14M",
            "-pix_fmt",
            "yuv420p",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-ar",
            "44100",
            "-shortest",
            "-movflags",
            "+faststart",
            out,
        ],
        check=True,
    )
    print("wrote", out)


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "--test":
        S_ = os.environ.get("TMPDIR", "/tmp")
        ts = [float(x) for x in sys.argv[2].split(",")]
        m = Image.new(
            "RGB",
            (len(ts) * 270 if len(ts) <= 8 else 8 * 270, 480 * ((len(ts) + 7) // 8)),
        )
        for j, t in enumerate(ts):
            im = frame(t).resize((270, 480))
            ImageDraw.Draw(im).text(
                (5, 5), f"{t:.1f} {shot_at(t)[1]['kind']}", fill=(255, 0, 0)
            )
            m.paste(im, ((j % 8) * 270, (j // 8) * 480))
        m.save(f"{S_}/v2test.jpg")
        print(len(SHOTS), "shots", [round(s["t1"] - s["t0"], 2) for s in SHOTS])
    else:
        main(sys.argv[1])
