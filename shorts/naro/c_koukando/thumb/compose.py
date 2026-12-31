"""素材を重ねてサムネにする。python3 thumb/compose.py 素材フォルダ 出力フォルダ（A・B・C・D）

書体は M PLUS 1p Black（OFL）。npm の @fontsource/m-plus-1p の woff2 を ttf にして thumb/fonts に置く（git には入れない）。
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.argv, args = sys.argv[:1], sys.argv[1:]
from compose import emblem, star

S, OUTFILE = Path(args[0]), Path(args[1])
W, H = 1920, 1080
FONT = HERE / "fonts/MPLUS1p-Black-ja.ttf"


def solid(mask, color):
    im = Image.new("RGBA", mask.size, color)
    im.putalpha(mask)
    return im


def grow(mask, r):
    # 円い太らせ
    return mask.filter(ImageFilter.GaussianBlur(r * 0.5)).point(lambda v: min(255, max(0, (v - 6) * 9)))


def ramp(size, stops):
    w, h = size
    y = np.linspace(0, 1, h)
    rows = np.stack([np.interp(y, [p for p, _ in stops], [c[i] for _, c in stops]) for i in range(3)], 1)
    return Image.fromarray(np.repeat(rows[:, None], w, 1).astype("uint8"), "RGB")


def words(im, text, x, y, size, stops, edge="#2a0f3c", outer="#ffffff", tilt=-5, slant=0.13, glow="#ff4fb4"):
    """斜体＋二重ふち＋光。x, y は左上。"""
    f = ImageFont.truetype(str(FONT.with_name("MPLUS1p-Black-latin.ttf") if text.isascii() else FONT), size)
    pad = 130
    box = f.getbbox(text)

    def layer_mask(k):
        m = Image.new("L", (box[2] + pad * 2, box[3] + pad * 2))
        ImageDraw.Draw(m).text((pad, pad), text, 255, font=f, stroke_width=round(size * k))
        return m.transform(m.size, Image.Transform.AFFINE, (1, slant, -slant * m.height / 2, 0, 1, 0), Image.Resampling.BICUBIC)

    m, mid, big = layer_mask(0.012), layer_mask(0.085), layer_mask(0.135)
    layer = Image.new("RGBA", m.size)
    layer.alpha_composite(solid(big.filter(ImageFilter.GaussianBlur(24)), glow))
    layer.alpha_composite(solid(big, outer))
    layer.alpha_composite(solid(mid, edge))
    b = m.getbbox()
    face = Image.new("RGB", m.size)
    face.paste(ramp((b[2] - b[0], b[3] - b[1]), stops), b[:2])
    layer.paste(face, (0, 0), m)
    layer = layer.rotate(-tilt, resample=Image.Resampling.BICUBIC, expand=True)
    im.alpha_composite(layer, (max(0, x - pad), max(0, y - pad)), (max(0, pad - x), max(0, pad - y)))


def cut(name, width, bright=1.08):
    a = Image.open(S / f"{name}.png").convert("RGBA")
    a = a.resize((width, a.height * width // a.width), Image.Resampling.LANCZOS)
    a = a.crop(a.getchannel("A").point(lambda v: 255 * (v > 20)).getbbox())
    alpha = a.getchannel("A")
    a = ImageEnhance.Color(ImageEnhance.Brightness(a.convert("RGB")).enhance(bright)).enhance(1.22).convert("RGBA")
    a.putalpha(alpha)
    return a


def paste(im, a, x, y, edge=0, glow=None):
    al = Image.new("L", (W, H))
    al.paste(a.getchannel("A"), (x, y))
    if glow:
        im.alpha_composite(solid(al.filter(ImageFilter.MaxFilter(15)).filter(ImageFilter.GaussianBlur(26)), glow))
    if edge:
        im.alpha_composite(solid(grow(al, edge), "#ffffff"))
    full = Image.new("RGBA", (W, H))
    full.paste(a, (x, y))
    im.alpha_composite(full)


def number(im, kind, x, y, w):
    e = emblem(kind)
    k = w / (e.width - 252)
    e = e.resize((round(e.width * k), round(e.height * k)), Image.Resampling.LANCZOS)
    im.alpha_composite(e, (round(x - e.width / 2), max(0, round(y - e.height / 2))))


def heart(im, x, y, r, angle):
    n = r * 4
    m = Image.new("L", (n, n))
    t = np.linspace(0, 2 * np.pi, 200)
    px = n / 2 + r * np.sin(t) ** 3
    py = n / 2 - r / 16 * (13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t))
    ImageDraw.Draw(m).polygon(list(zip(px, py)), 255)
    m = m.rotate(angle, resample=Image.Resampling.BICUBIC)
    lay = solid(m.filter(ImageFilter.GaussianBlur(r / 4)), "#ff3d9a")
    lay.alpha_composite(solid(grow(m, r * 0.25), "#ffffff"))
    body = ramp((n, n), [(0.25, (255, 140, 190)), (0.75, (255, 42, 120))]).convert("RGBA")
    body.putalpha(m)
    lay.alpha_composite(body)
    im.alpha_composite(lay, (x - n // 2, y - n // 2))


PINK = [(0, (255, 255, 255)), (0.35, (255, 176, 222)), (1, (255, 48, 146))]
WHITE = [(0, (255, 255, 255)), (1, (255, 240, 250))]
GOLD = [(0, (255, 255, 225)), (0.45, (255, 226, 60)), (1, (255, 138, 0))]
BLUE = [(0, (255, 255, 255)), (0.4, (170, 236, 255)), (1, (52, 140, 255))]


def backdrop(stops, blur=5, k=0.78, flip=False):
    room = Image.open(S / "room.png").convert("RGB").resize((W, H))
    if flip:
        room = room.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    room = ImageEnhance.Color(room.filter(ImageFilter.GaussianBlur(blur))).enhance(1.25)
    return Image.blend(room, ImageChops.multiply(room, ramp((W, H), stops)), k).convert("RGBA")


def shine(im, cx, cy, color="#fff3c4", power=80, halo="#ffe9a8"):
    rays = Image.new("L", (W, H))
    d = ImageDraw.Draw(rays)
    for i in range(24):
        a, b = np.radians(i * 15), np.radians(i * 15 + 6)
        d.polygon([(cx, cy), (cx + 2200 * np.cos(a), cy + 2200 * np.sin(a)), (cx + 2200 * np.cos(b), cy + 2200 * np.sin(b))], power)
    im.alpha_composite(solid(rays.filter(ImageFilter.GaussianBlur(4)), color))
    m = Image.new("L", (W, H))
    ImageDraw.Draw(m).ellipse((cx - 420, cy - 380, cx + 420, cy + 380), 215)
    im.alpha_composite(solid(m.filter(ImageFilter.GaussianBlur(110)), halo))


def arrow(im, x, y):
    """(x, y) が矢じりの先。"""
    m = Image.new("L", (W, H))
    d = ImageDraw.Draw(m)
    d.line([(x + 27, y - 120), (x + 34, y - 87), (x + 20, y - 52)], 255, 26, joint="curve")
    d.polygon([(x - 20, y - 67), (x + 60, y - 47), (x, y)], 255)
    im.alpha_composite(solid(grow(m, 16), "#ffffff"))
    im.alpha_composite(solid(m, "#ff2438"))


def sparkle(im, hearts, stars):
    for h in hearts:
        heart(im, *h)
    d = ImageDraw.Draw(im)
    for x, y, r in stars:
        star(d, x, y, r, "#fffbe0")


def gauge(im, x, y, w):
    """満タンの好感度メーター。"""
    m = Image.new("L", (W, H))
    ImageDraw.Draw(m).rounded_rectangle((x, y, x + w, y + 84), 42, 255)
    im.alpha_composite(solid(m.filter(ImageFilter.GaussianBlur(28)), "#ff4fb4"))
    im.alpha_composite(solid(m, "#ffffff"))
    m = Image.new("L", (W, H))
    ImageDraw.Draw(m).rounded_rectangle((x + 10, y + 10, x + w - 10, y + 74), 32, 255)
    bar = np.zeros((H, W, 3), "uint8")
    k = np.clip((np.arange(W) - x) / w, 0, 1)
    for i, (p, q) in enumerate(((255, 255), (70, 214), (150, 40))):
        bar[..., i] = p + (q - p) * k
    im.paste(Image.fromarray(bar), (0, 0), m)
    heart(im, x + 14, y + 40, 58, 12)


def plan_a():
    """教室。みんなは一けた、美少女だけ100。"""
    im = backdrop([(0, (240, 150, 255)), (0.5, (170, 130, 255)), (1, (70, 80, 215))], k=1)
    shine(im, 1130, 330)
    for i, (x, k) in enumerate(((150, "5"), (385, "12"), (620, "3"))):
        a = cut(f"extra{i}", 620, 1.0)
        paste(im, a, x - a.width // 2, 815)
        number(im, k, x, 757, 62 if len(k) == 1 else 108)
    g = cut("girl", 1290)
    paste(im, g, 1130 - g.width // 2, 292, 14, "#ffd34d")
    number(im, "100", 1130, 150, 500)
    paste(im, cut("boy", 960), 1330, 500, 14, "#7a4dff")
    words(im, "もしも", 45, 15, 140, WHITE)
    words(im, "好感度が", 40, 165, 200, PINK)
    words(im, "見えたら？", 50, 405, 165, WHITE)
    words(im, "あなた", 1545, 190, 112, WHITE, outer="#ff2f55", tilt=4, slant=0.1)
    arrow(im, 1718, 475)
    sparkle(im, ((1450, 345, 44, -16), (1440, 95, 30, 14)), ((835, 80, 34), (1500, 200, 30)))
    return im


def plan_d():
    """A の構図に C の文字組み。"""
    im = backdrop([(0, (240, 150, 255)), (0.5, (170, 130, 255)), (1, (70, 80, 215))], k=1)
    shine(im, 1180, 330)
    for i, (x, k) in enumerate(((150, "5"), (385, "12"), (620, "3"))):
        a = cut(f"extra{i}", 620, 1.0)
        paste(im, a, x - a.width // 2, 815)
        number(im, k, x, 757, 62 if len(k) == 1 else 108)
    g = cut("girl", 1290)
    paste(im, g, 1165 - g.width // 2, 292, 14, "#ffd34d")
    number(im, "100", 1190, 150, 450)
    paste(im, cut("boy", 960), 1330, 500, 14, "#7a4dff")
    words(im, "もしも自分への", 45, 15, 118, WHITE)
    words(im, "好感度が", 40, 160, 200, PINK)
    words(im, "見えたら？", 40, 395, 178, GOLD, edge="#5a1400", glow="#ffb300")
    words(im, "あなた", 1545, 190, 112, WHITE, outer="#ff2f55", tilt=4, slant=0.1)
    arrow(im, 1718, 475)
    sparkle(im, ((1450, 345, 44, -16), (1490, 90, 30, 14)), ((1500, 200, 30),))
    return im


def plan_b():
    """左右に割って、みんなの3と美少女の100をくらべる。"""
    left = backdrop([(0, (110, 160, 235)), (1, (40, 60, 140))], k=1)
    right = backdrop([(0, (255, 140, 225)), (1, (200, 80, 255))], k=1, flip=True)
    shine(right, 1330, 480, power=110)
    a = cut("mob", 1330, 0.95)
    paste(left, a, 385 - a.width // 2, 255, 0, "#67b7ff")
    g = cut("girl", 1400)
    paste(right, g, 1330 - g.width // 2, 205, 16, "#ffd34d")
    zig = [(870, -10), (760, 390), (850, 430), (700, 1090)]
    m = Image.new("L", (W, H))
    ImageDraw.Draw(m).polygon(zig + [(W, 1090), (W, -10)], 255)
    im = left
    im.paste(right, (0, 0), m)
    ln = Image.new("L", (W, H))
    ImageDraw.Draw(ln).line(zig, 255, 20, joint="curve")
    im.alpha_composite(solid(grow(ln, 24), "#1c1030"))
    im.alpha_composite(solid(ln, "#ffffff"))
    words(im, "みんな", 60, 20, 170, WHITE, outer="#2f7dff", glow="#1b57d8")
    words(im, "学校一の美少女", 930, 12, 125, WHITE, outer="#ff2f86", tilt=-2)
    words(im, "好感度", 35, 735, 88, WHITE, outer="#2f7dff", glow="#1b57d8")
    number(im, "3", 200, 962, 128)
    number(im, "100", 1270, 905, 640)
    sparkle(im, ((1780, 380, 58, -14), (925, 420, 46, 18)), ((1810, 600, 36), (900, 640, 28), (1740, 250, 26)))
    return im


def plan_c():
    """美少女の大きなアップと MAX の文字。"""
    im = backdrop([(0, (190, 110, 255)), (0.6, (255, 110, 210)), (1, (235, 110, 255))], blur=11, k=1)
    shine(im, 1400, 480, "#ffd9f3", 95, "#ffc4ee")
    g = cut("girl", 1760)
    paste(im, g, 1400 - g.width // 2, 95, 16, "#ff5fc0")
    words(im, "もしも美少女の", 45, 15, 118, WHITE)
    words(im, "好感度が", 40, 160, 200, PINK)
    words(im, "MAX", 45, 370, 300, GOLD, edge="#5a1400", glow="#ffb300")
    words(im, "だったら？", 70, 690, 145, WHITE)
    gauge(im, 100, 968, 790)
    sparkle(im, ((1010, 330, 50, 18), (1810, 210, 62, -16), (1830, 560, 40, 12)), ((985, 130, 32), (1850, 400, 30), (960, 620, 26)))
    return im


OUTFILE.mkdir(parents=True, exist_ok=True)
sheet = Image.new("RGB", (1280 * 2, 720 * 2), "#202028")
for i, (n, plan) in enumerate((("A", plan_a), ("B", plan_b), ("C", plan_c), ("D", plan_d))):
    im = plan().convert("RGB")
    im.save(OUTFILE / f"thumb_{n}.png")
    small = im.resize((1280, 720), Image.Resampling.LANCZOS)
    small.save(OUTFILE / f"thumb_{n}.jpg", quality=94)
    sheet.paste(small, (i % 2 * 1280, i // 2 * 720))
sheet.save(OUTFILE / "sheet.jpg", quality=88)
