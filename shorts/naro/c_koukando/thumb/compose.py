"""素材を重ねてサムネにする。python3 thumb/compose.py 素材フォルダ 出力フォルダ（A・B・C・D1〜D3・E1・E2。後ろに案の名前を書くとそれだけ作る）

書体は M PLUS 1p の Black・ExtraBold・Bold（OFL）。npm の @fontsource/m-plus-1p の woff2 を ttf にして thumb/fonts に置く（git には入れない）。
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
    lay.alpha_composite(solid(grow(m, min(r * 0.25, 30)), "#ffffff"))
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


def gauge(im, x, y, w, h=84, r=58, fill=1):
    """好感度メーター。fill は満ち具合（0〜1）。"""
    m = Image.new("L", (W, H))
    ImageDraw.Draw(m).rounded_rectangle((x, y, x + w, y + h), h // 2, 255)
    if fill == 1:
        im.alpha_composite(solid(m.filter(ImageFilter.GaussianBlur(28)), "#ff4fb4"))
    im.alpha_composite(solid(grow(m, 12), "#4a1040" if fill == 1 else "#1d2440"))
    im.alpha_composite(solid(m, "#ffffff"))
    m = Image.new("L", (W, H))
    ImageDraw.Draw(m).rounded_rectangle((x + 8, y + 8, x + w - 8, y + h - 8), h // 2 - 8, 255)
    bar = np.zeros((H, W, 3), "uint8")
    k = np.clip((np.arange(W) - x) / w, 0, 1)
    for i, (p, q) in enumerate(((255, 255), (50, 190), (140, 50))):
        bar[..., i] = p + (q - p) * k
    if fill < 1:
        bar[:] = (70, 82, 120)
        bar[:, : round(x + 8 + (w - 16) * fill)] = (110, 200, 255)
        im.paste(Image.fromarray(bar), (0, 0), m)
        return
    im.paste(Image.fromarray(bar), (0, 0), m)
    ImageDraw.Draw(im, "RGBA").rounded_rectangle((x + 40, y + 15, x + w - 40, y + 15 + h // 6), h // 12, (255, 255, 255, 120))
    heart(im, x + 6, y + h // 2, r, 12)


def curve_arrow(im, p, q, r, w):
    """p から q をふくらみにして r へ飛ぶ矢印。"""
    m = Image.new("L", (W, H))
    d = ImageDraw.Draw(m)
    k = np.linspace(0, 1, 160)[:, None]
    pts = (1 - k) ** 2 * np.array(p) + 2 * k * (1 - k) * np.array(q) + k**2 * np.array(r)
    end = pts[-1]
    v = pts[-1] - pts[-12]
    v = v / np.hypot(*v)
    n = np.array((-v[1], v[0]))
    neck = end - v * w * 1.5
    for i, (x, y) in enumerate(pts):
        if (np.array((x, y)) - neck) @ v > 0 and i > 100:
            break
        s = w * (0.22 + 0.28 * i / 159)
        d.ellipse((x - s, y - s, x + s, y + s), 255)
    d.polygon([tuple(end), tuple(neck + n * w * 1.05), tuple(neck - n * w * 1.05)], 255)
    pink_arrow(im, m, min(p[1], q[1], r[1]), r[1])


def pink_arrow(im, m, y0, y1):
    im.alpha_composite(solid(m.filter(ImageFilter.MaxFilter(21)).filter(ImageFilter.GaussianBlur(24)), "#ff2f96"))
    im.alpha_composite(solid(m.filter(ImageFilter.MaxFilter(23)), "#ffffff"))
    body = ramp((W, H), [(y0 / H, (255, 120, 185)), (y1 / H, (255, 20, 105))]).convert("RGBA")
    body.putalpha(m)
    im.alpha_composite(body)


def love_arrow(im, x0, x1, y, h):
    """まどかから「あなた」へ向かう「好き」の矢印。"""
    m = Image.new("L", (W, H))
    k = h * 0.33
    ImageDraw.Draw(m).polygon(
        [(x0, y - k * 0.72), (x1 - h * 0.62, y - k), (x1 - h * 0.62, y - h * 0.62), (x1, y), (x1 - h * 0.62, y + h * 0.62), (x1 - h * 0.62, y + k), (x0, y + k * 0.72)], 255
    )
    m = m.filter(ImageFilter.GaussianBlur(5)).point(lambda v: min(255, max(0, (v - 110) * 12)))
    pink_arrow(im, m, y - h * 0.6, y + h * 0.6)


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


def base(meters=False, big_heart=False):
    """D 案の土台。A の構図に C の文字組み。"""
    im = backdrop([(0, (240, 150, 255)), (0.5, (170, 130, 255)), (1, (70, 80, 215))], k=1)
    shine(im, 1180, 330)
    if big_heart:
        heart(im, 1165, 590, 455, 0)
    for i, (x, k) in enumerate(((150, "5"), (385, "12"), (620, "3"))):
        a = cut(f"extra{i}", 620, 1.0)
        paste(im, a, x - a.width // 2, 815)
        number(im, k, x, 757, 62 if len(k) == 1 else 108)
        if meters:
            gauge(im, x - 92, 1030, 184, 38, fill=int(k) / 100 + 0.05)
    g = cut("girl", 1290)
    paste(im, g, 1165 - g.width // 2, 300, 14, "#ffd34d")
    words(im, "もしも自分への", 45, 15, 118, WHITE)
    words(im, "好感度が", 40, 160, 200, PINK)
    words(im, "見えたら？", 40, 395, 178, GOLD, edge="#5a1400", glow="#ffb300")
    return im


def you(im):
    words(im, "あなた", 1545, 190, 112, WHITE, outer="#ff2f55", tilt=4, slant=0.1)
    arrow(im, 1718, 475)


def plan_d1():
    """「好き！」の矢印。"""
    im = base()
    gauge(im, 965, 222, 470, 56, 44)
    number(im, "100", 1190, 108, 400)
    paste(im, cut("boy", 960), 1360, 470, 14, "#7a4dff")
    you(im)
    love_arrow(im, 1090, 1600, 1000, 128)
    words(im, "好き！", 1190, 945, 82, WHITE, edge="#8a0f4c", outer="#ff2f86", tilt=0, slant=0.1, glow="#ff2f96")
    sparkle(im, ((1500, 85, 40, 14), (1478, 335, 50, -16), (1875, 440, 28, 14), (885, 720, 34, 16), (850, 900, 26, -14), (1050, 1000, 56, -10)), ((1590, 130, 28),))
    return im


def plan_d2():
    """100 から「あなた」へ飛ぶ矢印と、後ろの大きなハート。"""
    im = base(big_heart=True)
    number(im, "100", 1180, 150, 440)
    paste(im, cut("boy", 960), 1330, 510, 14, "#7a4dff")
    curve_arrow(im, (1465, 150), (1740, 90), (1745, 480), 74)
    words(im, "好き！", 1500, 185, 100, WHITE, edge="#8a0f4c", outer="#ff2f86", tilt=-4, slant=0.1, glow="#ff2f96")
    words(im, "あなた", 1395, 925, 100, WHITE, outer="#ff2f55", tilt=-3, slant=0.1)
    sparkle(im, ((1850, 130, 46, 14), (1860, 350, 32, -12), (1455, 400, 36, -14)), ((1560, 60, 26), (880, 650, 24)))
    return im


def plan_d3():
    """みんなのメーターは空っぽ、まどかだけ満タンであふれる。"""
    im = base(meters=True)
    number(im, "100", 1190, 112, 420)
    paste(im, cut("boy", 960), 1345, 500, 14, "#7a4dff")
    you(im)
    gauge(im, 880, 935, 560, 92, 74)
    words(im, "MAX", 1085, 925, 88, WHITE, edge="#8a0f4c", outer="#ff2f86", tilt=0, slant=0.12, glow="#ff2f96")
    sparkle(
        im,
        ((1440, 905, 44, 16), (1500, 85, 44, 14), (1475, 240, 34, -14), (1480, 400, 52, -16), (870, 760, 40, 16), (900, 640, 26, -12), (1870, 440, 28, 12)),
        ((1590, 130, 28),),
    )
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


# ---- 参考の色設計：暗い青・紫の背景 × 蛍光色 ----
HOT = [(0, (255, 200, 240)), (0.3, (255, 70, 190)), (0.56, (255, 45, 185)), (0.6, (110, 120, 255)), (0.75, (40, 190, 255)), (1, (70, 255, 255))]
LEMON = [(0, (255, 255, 0)), (1, (255, 250, 0))]
ICE = [(0, (235, 255, 255)), (0.45, (120, 235, 255)), (0.8, (0, 225, 255)), (1, (30, 160, 255))]
FIRE = [(0, (255, 255, 60)), (0.4, (255, 232, 0)), (1, (255, 96, 0))]
SNOW = [(0, (255, 255, 255)), (1, (244, 244, 255))]


def neon(im, text, x, y, size, stops, edge="#120a30", line="#e0125a", glow="#ff4fd0", rim=None, side=None, shift=(0.028, 0.04), tilt=-5, slant=0.16, wide=0.115, blur=(36, 14, 5), face_font=None, body=0.012, track=0, fx=0, hollow=None, shine_up=1):
    """参考の文字の作り。下から、ネオンの光 → 右下へずらした赤い影 → 濃いふち → 立体の側面 → 白い細線 → 文字。"""
    name = face_font or ("MPLUS1p-Black-latin.ttf" if text.isascii() else FONT.name)
    f = ImageFont.truetype(str(FONT.with_name(name)), size)
    pad = 150
    box = f.getbbox(text)
    gap = round(size * track)

    def mask(k):
        m = Image.new("L", (box[2] + gap * (len(text) - 1) + pad * 2, box[3] + pad * 2))
        d = ImageDraw.Draw(m)
        if gap:
            # 字の間をあけて1字ずつ置く
            for i, ch in enumerate(text):
                one = Image.new("L", m.size)
                ImageDraw.Draw(one).text((pad + f.getlength(text[:i]) + gap * i, pad), ch, 255, font=f, stroke_width=round(size * k))
                m = ImageChops.lighter(m, one)
        else:
            d.text((pad, pad), text, 255, font=f, stroke_width=round(size * k))
        return m.transform(m.size, Image.Transform.AFFINE, (1, slant, -slant * m.height / 2, 0, 1, 0), Image.Resampling.BICUBIC)

    def extrude(m, dx, dy):
        out = m
        n = max(1, round(max(abs(dx), abs(dy)) * size))
        for i in range(1, n + 1):
            out = ImageChops.lighter(out, ImageChops.offset(m, round(dx * size * i / n), round(dy * size * i / n)))
        return out

    core = mask(body)
    big = mask(wide)
    if side:
        big = extrude(big, 0.02, 0.05)
    shade = extrude(big, *shift)
    layer = Image.new("RGBA", core.size)
    for r in blur:
        layer.alpha_composite(solid(shade.filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.GaussianBlur(r)), glow))
    layer.alpha_composite(solid(shade, line))
    layer.alpha_composite(solid(big, edge))
    if rim:
        m = mask(0.034)
        if side:
            layer.alpha_composite(solid(extrude(m, 0.02, 0.05), side))
        if face_font:
            # 画数の多い字：白い線は外まわりだけ。字の中のすき間は濃い色のまま残す
            r = round(size * 0.13) // 2 * 2 + 1
            inner = core.filter(ImageFilter.MaxFilter(r)).filter(ImageFilter.MinFilter(r))
            m = ImageChops.subtract(m, inner)
            layer.alpha_composite(solid(inner, hollow or edge))
        layer.alpha_composite(solid(m, rim))
    b = core.getbbox()
    face = Image.new("RGB", core.size)
    face.paste(ramp((b[2] - b[0], b[3] - b[1]), stops), b[:2])
    layer.paste(face, (0, 0), core)
    if fx:
        # つや：線の上のふちを白く、下のふちを少し濃く
        s = max(2, round(size * 0.016))
        layer.alpha_composite(solid(ImageChops.subtract(core, ImageChops.offset(core, s // 2, s)).point(lambda v: v * min(1, 0.35 * shine_up)), "#ffffff"))
        # キラキラ：線の太いところに小さく
        thick = np.argwhere(np.asarray(core.filter(ImageFilter.MinFilter(round(size * 0.05) // 2 * 2 + 1))) > 200)
        rnd = np.random.default_rng(3)
        spots = []
        for j in rnd.permutation(len(thick)):
            q = thick[j]
            if all(np.hypot(*(q - o)) > size * (0.42 if shine_up == 1 else 0.27) for o in spots):
                spots.append(q)
        for i, (sy, sx) in enumerate(spots[:fx]):
            r = size * (0.075, 0.05, 0.06)[i % 3]
            if shine_up > 1:
                r = size * (0.15, 0.06, 0.1, 0.05, 0.075)[i % 5] * shine_up / 2
            pts = [(sx + (r if j % 2 == 0 else r * 0.2) * np.sin(j * np.pi / 4), sy - (r if j % 2 == 0 else r * 0.2) * np.cos(j * np.pi / 4)) for j in range(8)]
            m = Image.new("L", core.size)
            ImageDraw.Draw(m).polygon(pts, 255)
            if shine_up > 1:
                # 星のまわりに、にじむ光
                g = Image.new("L", core.size)
                ImageDraw.Draw(g).ellipse((sx - r * 0.5, sy - r * 0.5, sx + r * 0.5, sy + r * 0.5), 235)
                g = g.filter(ImageFilter.GaussianBlur(r * 0.3))
                layer.alpha_composite(solid(ImageChops.multiply(g, core), "#ffffff"))
            layer.alpha_composite(solid(m.filter(ImageFilter.GaussianBlur(5)), "#ffffff"))
            layer.alpha_composite(solid(m, "#ffffff"))
    layer = layer.rotate(-tilt, resample=Image.Resampling.BICUBIC, expand=True)
    im.alpha_composite(layer, (max(0, x - pad), max(0, y - pad)), (max(0, pad - x), max(0, pad - y)))


def night_room(stops):
    """教室の明るさだけを使い、暗い青・紫の階調に置きかえる。"""
    room = Image.open(S / "room.png").convert("L").resize((W, H)).filter(ImageFilter.GaussianBlur(3))
    v = np.asarray(room) / 255
    v = np.clip((v - 0.1) / 0.85, 0, 1) ** 1.25
    rgb = np.stack([np.interp(v, [p for p, _ in stops], [c[i] for _, c in stops]) for i in range(3)], -1)
    return Image.fromarray(rgb.astype("uint8")).convert("RGBA")


def pop(a, contrast=1.14, colour=1.12):
    al = a.getchannel("A")
    b = ImageEnhance.Color(ImageEnhance.Contrast(a.convert("RGB")).enhance(contrast)).enhance(colour).convert("RGBA")
    b.putalpha(al)
    return b


def spark4(im, pts, color="#ffe600"):
    d = ImageDraw.Draw(im)
    for x, y, r in pts:
        q = [(x + (r if i % 2 == 0 else r * 0.24) * np.sin(i * np.pi / 4), y - (r if i % 2 == 0 else r * 0.24) * np.cos(i * np.pi / 4)) for i in range(8)]
        m = Image.new("L", (W, H))
        ImageDraw.Draw(m).polygon(q, 255)
        im.alpha_composite(solid(m.filter(ImageFilter.GaussianBlur(12)), color))
        d.polygon(q, color)


def neon_plan(stops, ray, halo, girl_glow, title):
    if stops:
        im = night_room(stops)
        shine(im, 1180, 420, ray, 70, halo)
    else:
        im = day_room()
    # 下と四すみを暗く落とす
    v = Image.new("L", (W, H), 175 if stops else 95)
    ImageDraw.Draw(v).ellipse((-150, -330, W + 150, H + 100), 0)
    im.alpha_composite(solid(v.filter(ImageFilter.GaussianBlur(150)), "#080428"))
    for i, (x, k) in enumerate(((150, "5"), (385, "12"), (620, "3"))):
        a = pop(cut(f"extra{i}", 620, 0.92))
        paste(im, a, x - a.width // 2, 815, 0, "#22a7ff")
        neon(im, k, x - (29 if len(k) == 1 else 62), 677, 96, ICE, edge="#04113f", line="#4fc3ff", glow="#1590ff", shift=(0.0, 0.02), tilt=0, slant=0.05, wide=0.1)
    g = pop(cut("girl_neon", 1290, 1.02))
    paste(im, g, 1165 - g.width // 2, 300, 10, girl_glow)
    neon(im, "100", 985, -48, 255, FIRE, edge="#140008", line="#ff2a2a", glow="#ff2020", rim="#ff1c1c", shift=(0.012, 0.016), tilt=0, slant=0.06)
    paste(im, pop(cut("boy", 960)), 1360, 470, 10, "#19b8ff")
    title(im)
    neon(im, "あなた", 1545, 180, 112, SNOW, edge="#100818", line="#e8123c", glow="#ff5fd0", shift=(0.05, 0.05), tilt=4, slant=0.1)
    arrow(im, 1718, 475)
    love_arrow(im, 1090, 1600, 1000, 128)
    neon(im, "好き！", 1190, 938, 84, SNOW, edge="#5a0036", line="#5a0036", glow="#ff2f96", tilt=0, slant=0.1)
    for h in ((1650, 95, 40, 14), (1478, 335, 50, -16), (1875, 440, 28, 14), (885, 720, 34, 16), (850, 900, 26, -14), (1050, 1000, 56, -10)):
        heart(im, *h)
    spark4(im, ((1585, 170, 24), (905, 640, 24), (1840, 110, 28), (30, 330, 26), (880, 345, 26)))
    return im


def title_yellow(im):
    """べた塗りの黄色と白に、真っ黒の太ふちと黒い影。"""
    k = dict(edge="#000000", line="#000000", glow="#000010", wide=0.125)
    neon(im, "もしも自分への", 45, 5, 118, SNOW, **k)
    neon(im, "見えたら？", 40, 390, 178, SNOW, **k)
    neon(im, "好感度が", 40, 150, 200, LEMON, **k)


def title_pink(im):
    """桃から水色の立体文字と、赤い影のついた白い文字。"""
    neon(im, "もしも自分への", 45, 5, 118, SNOW)
    neon(im, "見えたら？", 40, 390, 178, SNOW)
    neon(im, "好感度が", 40, 148, 200, HOT, edge="#2a0630", rim="#ffffff", side="#7a35e8")


def plan_e1():
    """青 × 蛍光の黄色。"""
    return neon_plan([(0, (6, 6, 40)), (0.35, (12, 28, 125)), (0.7, (20, 82, 235)), (1, (70, 185, 255))], "#2ad0ff", "#3f7dff", "#3fd8ff", title_yellow)


def plan_e2():
    """紫 × 蛍光の桃と水色。"""
    return neon_plan([(0, (20, 6, 50)), (0.35, (62, 20, 135)), (0.7, (128, 50, 220)), (1, (215, 110, 255))], "#ff6bf0", "#a13bff", "#ff5fe0", title_pink)


def blue_sky():
    im = ramp((W, H), [(0, (0, 96, 255)), (0.35, (30, 150, 255)), (0.6, (110, 205, 255)), (1, (170, 228, 255))]).convert("RGBA")
    rnd = np.random.default_rng(7)
    for cx, cy, w in ((170, 250, 200), (640, 330, 230), (900, 420, 240), (1480, 235, 230), (1760, 150, 170), (1560, 470, 260)):
        m = Image.new("L", (W, H))
        d = ImageDraw.Draw(m)
        for k in np.linspace(-1, 1, 9):
            r = w * (0.3 - 0.17 * abs(k)) * rnd.uniform(0.85, 1.2)
            d.ellipse((cx + k * w * 0.8 - r, cy - r * 1.15, cx + k * w * 0.8 + r, cy + r * 0.8), 255)
        d.rectangle((0, cy + w * 0.12, W, H), 0)
        m = m.filter(ImageFilter.GaussianBlur(5))
        im.alpha_composite(solid(m, "#bfe2ff"))
        im.alpha_composite(solid(ImageChops.darker(m, ImageChops.offset(m, -8, -14)), "#ffffff"))
    return im


def day_room():
    """青空の見える昼の教室。人物と文字が浮くよう、室内だけ少し青紫に寄せる。"""
    room = Image.open(S / "room_day.png").convert("RGBA").resize((W, H))
    al = room.getchannel("A")
    c = ImageEnhance.Color(ImageEnhance.Contrast(room.convert("RGB")).enhance(1.12)).enhance(1.35)
    c = Image.blend(c, ImageChops.multiply(c, ramp((W, H), [(0, (205, 200, 255)), (1, (150, 130, 235))])), 0.62).convert("RGBA")
    c.putalpha(al)
    im = blue_sky()
    im.alpha_composite(c)
    return im.convert("RGB").filter(ImageFilter.GaussianBlur(2.2)).convert("RGBA")


def plan_f():
    """E2 の人物と文字に、青空の見える教室。"""
    return neon_plan(None, None, None, "#ff5fe0", title_pink)


def classroom():
    """奥行きのある教室。黒板・蛍光灯・右の窓の青空・席の生徒。"""
    room = Image.open(S / "class3d.png").convert("RGBA").resize((W, H))
    al = room.getchannel("A")
    c = ImageEnhance.Color(ImageEnhance.Contrast(room.convert("RGB")).enhance(1.1)).enhance(1.28)
    c = Image.blend(c, ImageChops.multiply(c, ramp((W, H), [(0, (196, 188, 255)), (1, (215, 180, 245))])), 0.55).convert("RGBA")
    c.putalpha(al)
    im = blue_sky()
    im.alpha_composite(c)
    im = im.convert("RGB").filter(ImageFilter.GaussianBlur(1.1)).convert("RGBA")
    # 右上の窓からの光
    m = Image.new("L", (W, H))
    d = ImageDraw.Draw(m)
    for x, w, k in ((1890, 150, 70), (1660, 110, 60), (1470, 80, 48)):
        d.polygon([(x, 60), (x + w, 60), (x + w - 900, H), (x - 980 - w, H)], k)
    im.alpha_composite(solid(m.filter(ImageFilter.GaussianBlur(26)), "#fff3cf"))
    return im


def plan_g():
    """教室に、E2 の人物と文字。"""
    import json

    im = classroom()
    spots = json.loads((S / "class3d.json").read_text())
    g = pop(cut("girl_neon", 1200, 1.02))
    paste(im, g, 1150 - g.width // 2, 325, 9, "#ff7fe6")
    neon(im, "100", 1010, -42, 240, FIRE, edge="#140008", line="#ff2a2a", glow="#ff2020", rim="#ff1c1c", shift=(0.012, 0.016), tilt=0, slant=0.06, blur=(26, 10, 5))
    paste(im, pop(cut("boy", 900)), 1400, 520, 9, "#58c8ff")
    k = dict(blur=(16, 6))
    neon(im, "もしも自分への", 40, -5, 116, SNOW, **k)
    neon(im, "見えたら？", 48, 358, 162, SNOW, **k)
    neon(im, "好感度が", 36, 135, 198, HOT, edge="#2a0630", rim="#ffffff", side="#7a35e8", **k)
    for who, n in (("mate2", "5"), ("mate3", "12"), ("mate4", "3")):
        x, y = spots[who]
        neon(im, n, round(x) - (25 if len(n) == 1 else 53), round(y) - 116, 84, ICE, edge="#04113f", line="#4fc3ff", glow="#1590ff", shift=(0.0, 0.02), tilt=0, slant=0.05, wide=0.1, blur=(12, 5))
    neon(im, "あなた", 1560, 205, 108, SNOW, edge="#100818", line="#e8123c", glow="#ff5fd0", shift=(0.05, 0.05), tilt=4, slant=0.1, blur=(14, 5))
    arrow(im, 1745, 512)
    love_arrow(im, 1090, 1610, 1000, 124)
    neon(im, "好き！", 1195, 940, 82, SNOW, edge="#5a0036", line="#5a0036", glow="#ff2f96", tilt=0, slant=0.1, blur=(14, 5))
    for h in ((1495, 330, 48, -16), (1440, 455, 30, 14), (905, 735, 32, 16), (1050, 1000, 54, -10)):
        heart(im, *h)
    spark4(im, ((925, 345, 28), (905, 590, 22), (28, 320, 24)))
    return im


SOFT = dict(blur=(16, 6))


def title_stack(im, top=16, gap=5):
    """4行を上からつめる。ふちと影まで含めた形が、前の行と当たらない位置に置く。"""
    k = dict(edge="#2a0630", side="#7a35e8", hollow="#561a78")
    pale = [(0, (255, 255, 255)), (0.5, (255, 250, 255)), (0.62, (255, 200, 242)), (1, (255, 130, 218))]
    lines = (
        ("もしも", 48, 84, SNOW, dict(wide=0.105, shift=(0.02, 0.025)), (16, 6)),
        ("自分への", 42, 112, SNOW, dict(wide=0.105, shift=(0.02, 0.025)), (16, 6)),
        ("好感度", 36, 198, HOT, dict(k, wide=0.1, rim="#ffffff", face_font="MPLUS1p-ExtraBold-ja.ttf", body=0.003, track=0.03, fx=10, shine_up=1.6), (16, 6)),
        ("が見えたら？", 48, 104, pale, dict(k, wide=0.105, line="#ff1458", glow="#ff2fc4", rim="#ff3fc0", shift=(0.035, 0.045), face_font="MPLUS1p-Black-ja.ttf", body=0.006, fx=4), (30, 16, 8, 5)),
    )
    taken = np.zeros((H, W), bool)
    todo = []
    for text, x, size, stops, opt, blur in lines:
        shape = Image.new("RGBA", (W, H))
        base = 330
        neon(shape, text, x, base, size, stops, blur=(), **opt)
        ink = np.asarray(shape.getchannel("A")) > 90
        rows = np.where(ink.any(1))[0]
        first, last = rows[0], rows[-1]
        y = top - first
        while True:
            lo, hi = first + y, last + y + 1
            if not (ink[first : last + 1] & taken[lo:hi]).any():
                break
            y += 1
        for g in range(-gap, 1):
            taken[lo + g : hi + g] |= ink[first : last + 1]
        # 次の行のために、下へ gap だけ余白をとる
        for g in range(1, gap + 1):
            taken[lo + g : hi + g] |= ink[first : last + 1]
        todo.append((text, x, base + y, size, stops, opt, blur))
    # 光は先に全部しき、文字の本体を上に重ねる（光が前の行の文字にかからない）
    for text, x, y, size, stops, opt, blur in todo:
        neon(im, text, x, y, size, stops, blur=blur, **opt)
    for text, x, y, size, stops, opt, blur in todo:
        neon(im, text, x, y, size, stops, blur=(), **opt)


def ref_layout():
    """左上に4段の文字、中央に美少女、右に横顔の「あなた」、後ろに生徒。"""
    import json

    im = classroom()
    spots = json.loads((S / "class3d.json").read_text())
    g = pop(cut("girl_ref", 1300, 1.02))
    paste(im, g, 1050 - g.width // 2, 290, 9, "#ff7fe6")
    b = pop(cut("boy_ref", 1330, 1.06))
    paste(im, b, 1660 - b.width // 2, 262, 9, "#58c8ff")
    title_stack(im)
    for who, n in (("mate2", "5"), ("mate3", "12"), ("mate4", "3")):
        x, y = spots[who]
        neon(im, n, round(x) - (25 if len(n) == 1 else 53), round(y) - 112, 84, ICE, edge="#04113f", line="#4fc3ff", glow="#1590ff", shift=(0.0, 0.02), tilt=0, slant=0.05, wide=0.1, blur=(12, 5))
    neon(im, "あなた", 1530, 2, 112, SNOW, edge="#100818", line="#e8123c", glow="#ff5fd0", shift=(0.05, 0.05), tilt=-3, slant=0.1, blur=(14, 5))
    arrow(im, 1740, 300)
    spark4(im, ((26, 300, 26), (800, 250, 28), (30, 470, 20)))
    return im


def hundred(im, x, y, size):
    neon(im, "100", x, y, size, FIRE, edge="#140008", line="#ff2a2a", glow="#ff2020", rim="#ff1c1c", shift=(0.012, 0.016), tilt=0, slant=0.06, blur=(26, 10, 5))


def plan_h1():
    """参考と同じ構図。頭の上に100、二人の間にハート。"""
    im = ref_layout()
    hundred(im, 850, -30, 220)
    for h in ((1355, 500, 52, -14), (1330, 640, 32, 14), (1350, 330, 30, 12), (825, 400, 42, 16)):
        heart(im, *h)
    return im


def plan_h2():
    """アプリの光る画面で「好感度100」。"""
    im = ref_layout()
    x, y, w, h = 858, 24, 590, 244
    m = Image.new("L", (W, H))
    ImageDraw.Draw(m).rounded_rectangle((x, y, x + w, y + h), 34, 255)
    im.alpha_composite(solid(m.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(24)), "#17c8ff"))
    im.alpha_composite(solid(m, "#5ff0ff"))
    m = Image.new("L", (W, H))
    ImageDraw.Draw(m).rounded_rectangle((x + 8, y + 8, x + w - 8, y + h - 8), 27, 240)
    im.alpha_composite(solid(m, "#0b1550"))
    neon(im, "好感度", x + 38, y + 44, 74, SNOW, face_font="MPLUS1p-Bold-ja.ttf", body=0, edge="#0b1550", line="#0b1550", glow="#0b1550", shift=(0, 0), tilt=0, slant=0, blur=(3,))
    hundred(im, x + 290, y - 16, 136)
    gauge(im, x + 58, y + 174, w - 100, 44, 36)
    for h_ in ((1355, 500, 52, -14), (1330, 640, 32, 14), (825, 400, 42, 16)):
        heart(im, *h_)
    return im


def plan_h3():
    """二人の間に「好き！」の大きなハート。"""
    im = ref_layout()
    hundred(im, 850, -26, 205)
    heart(im, 1385, 350, 150, -8)
    neon(im, "好き！", 1272, 262, 92, SNOW, edge="#8a0044", line="#8a0044", glow="#ff2f96", tilt=-6, slant=0.08, blur=(8,))
    for h in ((1335, 590, 40, -14), (1335, 700, 26, 14), (825, 400, 42, 16), (1500, 180, 30, 14)):
        heart(im, *h)
    return im


OUTFILE.mkdir(parents=True, exist_ok=True)
sheet = None
PLANS = (("A", plan_a), ("B", plan_b), ("C", plan_c), ("D1", plan_d1), ("D2", plan_d2), ("D3", plan_d3), ("E1", plan_e1), ("E2", plan_e2), ("F", plan_f), ("G", plan_g), ("H1", plan_h1), ("H2", plan_h2), ("H3", plan_h3))
PLANS = [p for p in PLANS if not args[2:] or p[0] in args[2:]]
for i, (n, plan) in enumerate(PLANS):
    im = plan().convert("RGB")
    im.save(OUTFILE / f"thumb_{n}.png")
    small = im.resize((1280, 720), Image.Resampling.LANCZOS)
    small.save(OUTFILE / f"thumb_{n}.jpg", quality=94)
    sheet = sheet or Image.new("RGB", (2560, 720 * ((len(PLANS) + 1) // 2)), "#202028")
    sheet.paste(small, (i % 2 * 1280, i // 2 * 720))
sheet.save(OUTFILE / "sheet.jpg", quality=88)
