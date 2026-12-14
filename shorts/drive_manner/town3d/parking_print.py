"""Sign faces, meter labels, replaceable LCD art and transparent time counter."""

from io import BytesIO
from math import cos, pi, sin
from pathlib import Path
from zipfile import ZipFile, ZipInfo

from PIL import Image, ImageDraw

from finish import image
from lettering import label, sign
from mesh import mat

PARK = "ハアカリパーク"
LOCK = "入庫後5分でロック板が上がります"
ONE = "1台1枠でお停めください"
BOTH = "枠をまたぐと、またいだ枠の料金がかかります"
RATE = "料金 30分 400円（架空）"
SCREENS = {
    "input": "駐車番号を入力",
    "3": "3番 400円",
    "4": "4番 400円",
    "thanks": "ありがとうございました",
}
PANEL = Path("out/parking")
DEEP, JADE, INK = "#063d40", "#00645a", "#112d31"
LEMON, PAPER, RED = "#ffca28", "#f7f8ef", "#bd301c"
LCD, MINT, GOLD = "#042425", "#bcfff0", "#ffd545"


def text(d, x, y, message, size, color=PAPER, weight="Black"):
    label(d, x, y, message, size, color, "Sans", weight)


def brand(d, x, y, r):
    # A seed and three staggered leaves. Repeated on the meter and both signs.
    for angle, scale, fill in [(-0.98, 0.78, "#79d5b9"), (0.06, 1, LEMON), (0.98, 0.78, PAPER)]:
        points = []
        for s in (-1, 1):
            for i in range(33):
                t = i / 32 if s == 1 else 1 - i / 32
                u = s * 0.32 * sin(t * pi) ** 0.8
                v = 0.08 + 1.54 * t * scale
                points.append(
                    (
                        x + r * (u * cos(angle) + v * sin(angle)),
                        y + r * (0.55 + u * sin(angle) - v * cos(angle)),
                    )
                )
        d.polygon(points, fill)
    d.ellipse((x - 0.17 * r, y + 0.64 * r, x + 0.17 * r, y + 0.98 * r), fill=LEMON)


def brand_band(d, w, h):
    d.rectangle((0, 0, w, h), fill=DEEP)
    brand(d, w * 0.196, h * 0.5, h * 0.35)
    text(d, w * 0.575, h * 0.51, PARK, min(w * 0.085, h * 0.59))


def rate(d, w, y, scale):
    def word(x, t, size, c):
        text(d, w * 0.5 + x * scale, y, t, size * scale, c)

    word(-553, "料金", 93, PAPER)
    word(-266, "30分", 156, PAPER)
    word(156, "400", 228, LEMON)
    word(431, "円", 131, LEMON)
    word(586, "（架空）", 48, PAPER)


def board():
    im = Image.new("RGB", (1440, 2048), PAPER)
    d = ImageDraw.Draw(im)
    brand_band(d, 1440, 220)
    text(d, 341, 436, "入庫後", 153, INK)
    text(d, 790, 416, "5", 342, RED)
    text(d, 1016, 435, "分", 207, RED)
    text(d, 1234, 435, "で", 140, INK)
    text(d, 720, 696, "ロック板が上がります", 128, INK)
    d.rectangle((0, 838, 1440, 1360), fill=LEMON)
    text(d, 720, 1001, "1台1枠", 286, INK)
    text(d, 720, 1241, "でお停めください", 124, INK)
    # Plan view of a car straddling two marked bays.
    d.rounded_rectangle((61, 1425, 426, 1745), 25, fill="#425452")
    for x in (90, 244, 397):
        d.line((x, 1460, x, 1722), fill=PAPER, width=11)
    d.line((87, 1461, 401, 1461), fill=PAPER, width=11)
    d.rounded_rectangle((170, 1481, 318, 1714), 31, fill=PAPER)
    for y in (1510, 1655):
        d.rounded_rectangle((182, y, 306, y + 34), 9, fill="#5d7271")
    for w, c in [(41, PAPER), (24, RED)]:
        d.line((96, 1446, 392, 1725), c, w)
        d.line((96, 1725, 392, 1446), c, w)
    text(d, 939, 1464, "枠をまたぐと、", 86, INK)
    text(d, 927, 1583, "またいだ枠の料金が", 92, RED)
    text(d, 927, 1700, "かかります", 88, INK)
    d.rectangle((0, 1812, 1440, 2048), fill=DEEP)
    rate(d, 1440, 1925, 1)
    return im


def beacon():
    im = Image.new("RGB", (1600, 1280), PAPER)
    d = ImageDraw.Draw(im)
    brand_band(d, 1600, 221)
    d.rectangle((0, 221, 1600, 805), fill=LEMON)
    d.rounded_rectangle((52, 272, 461, 749), 44, fill=DEEP)
    text(d, 267, 510, "P", 432)
    text(d, 754, 377, "料金", 138, DEEP)
    text(d, 1225, 368, "30分", 194, DEEP)
    text(d, 890, 622, "400", 351, RED)
    text(d, 1331, 640, "円", 209, RED)
    text(d, 1490, 719, "（架空）", 41, INK)
    text(d, 423, 948, "入庫後", 150, INK)
    text(d, 905, 937, "5分", 221, RED)
    text(d, 1250, 948, "で", 150, INK)
    text(d, 800, 1168, "ロック板が上がります", 139, INK)
    return im


def number(i):
    im = Image.new("RGB", (512, 416), DEEP)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 8, 503, 407), 22, outline=PAPER, width=6)
    d.rounded_rectangle((35, 56, 57, 359), 10, fill=LEMON)
    text(d, 270, 203, str(i), 393)
    return im


def lcd_top(d, mode):
    d.rectangle((0, 0, 1248, 128), fill="#07534e")
    brand(d, 77, 65, 40)
    text(d, 371, 64, PARK, 66, MINT, "Bold")
    text(d, 1042, 64, mode, 65, "#ffffff", "Bold")
    d.rectangle((0, 129, 1248, 134), fill=GOLD)


def display(key):
    im = Image.new("RGB", (1248, 576), LCD)
    d = ImageDraw.Draw(im)
    if key == "input":
        lcd_top(d, "番号入力")
        text(d, 624, 298, SCREENS[key], 152, "#ffffff")
        text(d, 624, 488, "番号を押して「確認」へ", 65, MINT, "Bold")
    elif key == "thanks":
        lcd_top(d, "精算完了")
        d.ellipse((542, 166, 706, 330), fill=MINT)
        d.line((570, 244, 611, 284, 680, 211), fill=LCD, width=23, joint="curve")
        text(d, 624, 443, SCREENS[key], 97, "#ffffff")
    else:
        lcd_top(d, "ご精算")
        d.rounded_rectangle((35, 186, 391, 515), radius=25, fill=MINT)
        text(d, 165, 340, key, 318, LCD)
        text(d, 309, 403, "番", 105, LCD)
        text(d, 737, 336, "400", 327, GOLD)
        text(d, 1112, 396, "円", 163, GOLD)
    return im


def timer(seconds):
    if seconds < 0 or seconds > 599:
        raise ValueError("Expected m:ss within 0:00 to 9:59")
    # Fixed cell positions keep the counter still across minute boundaries.
    im = Image.new("RGBA", (880, 428))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((10, 15, 870, 422), 53, fill=(0, 15, 19, 165))
    d.rounded_rectangle((9, 6, 871, 411), 51, fill=LCD, outline=PAPER, width=10)
    d.rounded_rectangle((22, 18, 858, 134), 38, fill="#07534e")
    d.rectangle((22, 71, 858, 123), fill="#07534e")
    alarm = seconds >= 300
    hue = "#ff6138" if alarm else GOLD
    d.rectangle((22, 123, 858, 131), fill=hue)
    brand(d, 97, 72, 34)
    text(d, 300, 70, "入庫後", 73, MINT)
    # The moving edge reaches the end stop precisely at 5:00.
    d.rounded_rectangle((454, 54, 801, 87), 15, fill=LCD)
    d.rounded_rectangle((454, 54, 454 + max(32, round(347 * min(1, seconds / 300))), 87), 15, fill=hue)
    if alarm:
        d.rounded_rectangle((24, 138, 856, 396), 36, fill="#9c2817")
        d.rectangle((24, 138, 856, 191), fill="#9c2817")
    digits = f"{seconds//60}:{seconds%60:02d}"
    for x, digit in zip([187, 344, 504, 710], digits):
        if digit == ":":
            for y in [219, 316]:
                d.ellipse((x - 23, y - 23, x + 23, y + 23), fill=GOLD if alarm else MINT)
        else:
            text(d, x, 263, digit, 286, "#ffffff" if alarm else GOLD)
    return im.resize((660, 321), Image.Resampling.LANCZOS)


def export_timer(all_frames=False):
    PANEL.mkdir(exist_ok=True, parents=True)
    with ZipFile(PANEL / "timer.zip", "w") as pack:
        for seconds in range(238, 301):
            buf = BytesIO()
            timer(seconds).save(buf, format="PNG")
            name = f"timer_{seconds:03}.png"
            pack.writestr(ZipInfo(name), buf.getvalue())
            if all_frames or seconds in (238, 280, 300):
                (PANEL / name).write_bytes(buf.getvalue())


def lettering():
    export_timer()
    for key in SCREENS:
        display(key).save(PANEL / f"screen_{key}.png")
    for name, sample in [("Parking rule", board()), ("Parking tariff", beacon())]:
        sample.save(PANEL / ("rules.png" if name == "Parking rule" else "rate.png"))
        sign(name, sample, 0.48, 2, "292817" if name == "Parking tariff" else None)
    for i in range(1, 7):
        sign(f"Bay {i}", number(i), 0.42, 1)
    im = Image.new("RGB", (1400, 280), DEEP)
    d = ImageDraw.Draw(im)
    brand(d, 148, 136, 92)
    text(d, 728, 137, "精 算 機", 208)
    sign("Meter header", im, 0.37, 2, "474331")
    im = Image.new("RGB", (960, 148), DEEP)
    brand_band(ImageDraw.Draw(im), 960, 148)
    sign("Meter name", im, 0.49, 1)
    mat(
        "Meter LCD",
        base="292929",
        rough=0.39,
        diff=image("Display input", display("input"), alpha=True),
        em="ffffff",
        glow=1.23,
        ao=0,
        cast=False,
    )
    # All key legends share a single atlas.
    im = Image.new("RGB", (768, 832))
    d = ImageDraw.Draw(im)
    for i, key in enumerate("123456789 0 "):
        x, y = (i % 3) * 256, (i // 3) * 208
        bg, fg = ("#f1f1e9", INK) if key != " " else ((JADE, PAPER) if i == 11 else ("#c64b22", PAPER))
        d.rectangle((x, y, x + 255, y + 207), fill=bg)
        text(
            d,
            x + 128,
            y + 100,
            key.strip() or ("確認" if i == 11 else "取消"),
            165 if key != " " else 91,
            fg,
        )
    sign("Meter keys", im, 0.39, 1)
    for key, value in [
        ("Number", "駐車番号"),
        ("Coin", "硬貨"),
        ("Bills", "紙幣　千円札"),
        ("Receipt", "領収書"),
        ("Change", "おつり"),
        ("Cash", "10・50・100・500円"),
        ("Exit", "出庫前に精算してください"),
    ]:
        h = 112
        size = int(94 * min(1, 5 / len(value)))
        im = Image.new("RGB", (540, h), PAPER if key in ("Cash", "Exit") else DEEP)
        d = ImageDraw.Draw(im)
        text(d, 270, 55, value, size, INK if key in ("Cash", "Exit") else PAPER, "Bold")
        sign("Meter " + key, im, 0.51, 1)
    im = Image.new("RGB", (960, 184), LEMON)
    d = ImageDraw.Draw(im)
    d.polygon([(25, 164), (110, 15), (195, 164)], INK)
    text(d, 110, 110, "!", 101, LEMON)
    text(d, 570, 91, "ロック板注意", 112, INK)
    sign("Flap warning", im, 0.58, 3)


if __name__ == "__main__":
    export_timer(True)
