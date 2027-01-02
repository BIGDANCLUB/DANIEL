"""ニュース解説 #6 たまごっちのサムネ 3案（12/29 ユーザー指定「サムネ弱い。もっと目を引く内容で。自堕落シリーズの作りも一部引用して」）。

python3 catmeme/make_thumb_news06_jd.py → thumbs/news_06_thumb_j1〜j3.png
自堕落シリーズから借りた所（make_thumb_fuchu / make_thumb_takunomi）：
- 字は少なく：下に大きな題名を1本（明朝の太い字・白いふち・外がぼんやり光る）＋その上に色の札を1つ
- 物を大きく：本物のたまごっち・箱を、影つきで手前に大きく置く
- 丸いシール（「半額」のシールの形）で、ひと言の数字を入れる
写真は backgrounds/news/06_tamagotchi（ユーザー提供）。猫はミームの素材。
"""
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import dopa as D
import kaisetsu as N
import make_thumb_fuchu as F
import make_thumb_takunomi as TK
import news_06_tamagotchi as K6

T = F.T
W, H = T.W, T.H
B6 = os.path.join(T.HERE, "backgrounds", "news", "06_tamagotchi")
RED, NAVY, GREEN = (220, 30, 45), (28, 40, 90), (25, 120, 90)


def cat(name, h, t=1.0, flip=False):
    img, a = D.cat_frame(name, t, int(h * 1.5), flip)
    rgb = (np.clip(img, 0, 1) * 255).astype(np.uint8)[..., ::-1]
    im = Image.fromarray(np.dstack([rgb, (np.clip(a, 0, 1) * 255).astype(np.uint8)]))
    im = im.crop(im.getbbox())
    return im.resize((int(im.width * h / im.height), h), Image.LANCZOS)


def pic(name, w=None, h=None, rot=0, edge=8):
    im = Image.open(os.path.join(B6, name)).convert("RGBA")
    k = (w / im.width) if w else (h / im.height)
    im = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS)
    if edge:
        fr = Image.new("RGBA", (im.width + 2 * edge, im.height + 2 * edge), (255, 255, 255, 255))
        fr.paste(im, (edge, edge), im)
        im = fr
    return im.rotate(rot, expand=True, resample=Image.BICUBIC) if rot else im


def seal(lines, d=210, fill=(255, 214, 0), ink=(225, 25, 30), rot=-12):
    """丸いシール（自堕落の「半額」シールの形）"""
    im = Image.new("RGBA", (d, d), (0, 0, 0, 0))
    ImageDraw.Draw(im).ellipse((4, 4, d - 4, d - 4), fill=fill + (255,), outline=ink + (255,), width=8)
    ts = [F.text_img(t, int(d * (0.30 if len(lines) == 1 else 0.24)), ink, edge=fill, st=1, shadow=False) for t in lines]
    y = (d - sum(t.height for t in ts) - 6 * (len(ts) - 1)) // 2
    for t in ts:
        if t.width > d - 36:
            t = t.resize((d - 36, int(t.height * (d - 36) / t.width)), Image.LANCZOS)
        im.alpha_composite(t, ((d - t.width) // 2, y))
        y += t.height + 6
    return im.rotate(rot, expand=True, resample=Image.BICUBIC)


def tag(img, text, col, cx, y, size=52):
    t = F.text_img(text, size, (255, 255, 255), edge=col, st=1, shadow=False)
    box = Image.new("RGBA", (t.width + 60, t.height + 28), col + (255,))
    ImageDraw.Draw(box).rectangle((5, 5, box.width - 6, box.height - 6), outline=(255, 255, 255, 255), width=3)
    box.alpha_composite(t, (30, 14))
    img.alpha_composite(box, (int(cx - box.width / 2), int(y)))
    return box.height


def title(img, text, col=RED, tagtext=None, tagcol=None, size=124):
    big = F.text_img(text, size, col, width=W - 150)
    if big.width > W - 30:
        k = (W - 30) / big.width
        big = big.resize((int(big.width * k), int(big.height * k)), Image.LANCZOS)
    by = H - big.height - 4
    if tagtext:
        tag(img, tagtext, tagcol or col, W / 2, by - 78)
    img.alpha_composite(big, ((W - big.width) // 2, by))


def rays(c0, c1, cx=640, cy=330, n=14):
    yy, xx = np.mgrid[0:H, 0:W]
    ang = np.arctan2(yy - cy, xx - cx)
    m = (np.sin(ang * n) > 0)[..., None]
    return Image.fromarray(np.where(m, np.array(c0), np.array(c1)).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2)).convert("RGBA")


def boxes(img, x0, y0, n=7, w=150):
    e = N.emoji("\U0001F4E6", w)
    k = 0
    for r, cnt in enumerate((4, 3, 2, 1)):
        for c in range(cnt):
            if k >= n:
                return
            TK.put(img, e, x0 + c * (w - 12) + r * (w - 12) // 2, y0 - r * (w - 34), sh=(r == 0))
            k += 1


def j1():
    """「60億円の損」：水色のしま・上にたまごっちの絵・左に本物の箱と「完売」・右に箱の山と「返品」・まん中にあわてる猫"""
    img = Image.open(os.path.join(B6, "bg_blue.png")).convert("RGBA").resize((W, H), Image.LANCZOS)
    TK.put(img, pic("key.jpg", w=560, edge=6), (W - 572) // 2, 8)
    boxes(img, 830, 420, 9, 150)
    c = cat(K6.PANIC, 470)
    img.alpha_composite(c, ((W - c.width) // 2 + 10, 190))
    TK.put(img, pic("pack1.jpg", h=450, rot=7), 20, 120)
    img.alpha_composite(seal(["完売"], 190), (250, 110))
    img.alpha_composite(seal(["返品"], 170, fill=(40, 40, 60), ink=(255, 255, 255), rot=10), (1080, 150))
    title(img, "たまごっちで60億円の損", RED, "4000万個 売れたのに", NAVY)
    img.convert("RGB").save(os.path.join(T.HERE, "thumbs", "news_06_thumb_j1.png"))


def j2():
    """「売れすぎて大赤字」：左は大ブーム（黄色・完売）、右は在庫の山（暗い・泣く猫）を、ななめに半分ずつ"""
    left = rays((255, 222, 40), (255, 205, 0), 300, 300)
    right = rays((40, 48, 82), (30, 36, 66), 980, 300)
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).polygon([(700, 0), (W, 0), (W, H), (560, H)], fill=255)
    img = left.copy()
    img.paste(right, (0, 0), m)
    ImageDraw.Draw(img).line([(700, 0), (560, H)], fill=(255, 255, 255, 255), width=12)
    # 左：大ブーム
    c = cat(K6.EXC, 400)
    img.alpha_composite(c, (300, 150))
    TK.put(img, pic("pack1.jpg", h=420, rot=6), 16, 95)
    img.alpha_composite(seal(["完売"], 180), (215, 60))
    tag(img, "1997年 どこにも売ってない", GREEN, 330, 14, 40)
    # 右：在庫の山
    boxes(img, 700, 410, 10, 150)
    c = cat(K6.CRY, 360)
    img.alpha_composite(c, (940, 150))
    img.alpha_composite(seal(["損失", "60億円"], 200, fill=(225, 25, 30), ink=(255, 255, 255), rot=10), (700, 96))
    tag(img, "1999年 山ほど余った", NAVY, 985, 14, 40)
    title(img, "売れすぎて大赤字", RED, "たまごっち", RED)
    img.convert("RGB").save(os.path.join(T.HERE, "thumbs", "news_06_thumb_j2.png"))


def j3():
    """「作りすぎた たまごっち」：まん中に本物のたまごっちを特大で（画面に猫の顔）・お金が飛んでいく・おこる猫と気まずい猫"""
    img = rays((255, 120, 60), (240, 70, 50), 640, 300, 16)
    TK.put(img, pic("key.jpg", w=430, edge=6), 14, 12)
    money = N.emoji("\U0001F4B8", 150)
    for x, y, r in ((470, 60, 15), (760, 30, -10), (880, 180, 20), (380, 240, -18), (930, 360, 8)):
        img.alpha_composite(money.rotate(r, expand=True, resample=Image.BICUBIC), (x, y))
    c = cat(K6.AWK, 430)
    img.alpha_composite(c, (10, 210))
    c = cat(K6.RAGE, 520, flip=True)
    img.alpha_composite(c, (W - c.width - 70, 110))
    tama = Image.open(os.path.join(B6, "tama_cut.png")).convert("RGBA")
    tama = tama.resize((430, int(tama.height * 430 / tama.width)), Image.LANCZOS).rotate(-8, expand=True, resample=Image.BICUBIC)
    TK.put(img, tama, (W - tama.width) // 2, 110)
    face = cat(K6.KIT, 200)
    face = face.crop((0, 0, face.width, int(face.height * 0.62)))
    face = face.resize((150, int(face.height * 150 / face.width)), Image.LANCZOS)
    img.alpha_composite(face, (W // 2 - 75 - 14, 110 + tama.height // 2 - face.height // 2 + 18))
    img.alpha_composite(seal(["損失", "60億円"], 220), (830, 70))
    title(img, "作りすぎた たまごっち", RED, "売れた数は 4000万個", NAVY)
    img.convert("RGB").save(os.path.join(T.HERE, "thumbs", "news_06_thumb_j3.png"))


def burst(text, w=330, h=150, n=18, rot=-7):
    """ギザギザの札（黄色に赤い字）。大ブームの勢いを出す"""
    S = 3
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
    cx, cy = w * S / 2, h * S / 2
    pts = []
    for k in range(n * 2):
        r = 1.0 if k % 2 == 0 else 0.80
        a_ = np.pi * k / n
        pts.append((cx + np.cos(a_) * (w * S / 2 - 10) * r, cy + np.sin(a_) * (h * S / 2 - 10) * r))
    d = ImageDraw.Draw(im)
    d.polygon(pts, fill=(255, 226, 0, 255))
    d.line(pts + [pts[0]], fill=(225, 25, 30, 255), width=5 * S, joint="curve")
    im = im.resize((w, h), Image.LANCZOS)
    t = F.text_img(text, int(h * 0.40), (225, 25, 30), edge=(255, 255, 255), st=5, shadow=False)
    if t.width > w - 70:
        t = t.resize((w - 70, int(t.height * (w - 70) / t.width)), Image.LANCZOS)
    im.alpha_composite(t, ((w - t.width) // 2, (h - t.height) // 2))
    return im.rotate(rot, expand=True, resample=Image.BICUBIC)


def role(img, text, cx, y, size=46):
    """名札（動画と同じ白い札に黒い字）"""
    t = F.J.font(size)
    d0 = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
    tw = int(d0.textlength(text, font=t))
    box = Image.new("RGBA", (tw + 40, size + 26), (255, 255, 255, 255))
    d = ImageDraw.Draw(box)
    d.rectangle((0, 0, box.width - 1, box.height - 1), outline=(0, 0, 0, 255), width=4)
    d.text((20, 8), text, font=t, fill=(0, 0, 0, 255))
    img.alpha_composite(box, (int(cx - box.width / 2), int(y)))


def jfinal():
    """12/30 ユーザー指定：案1（60億円の損）をもとに、①猫に「バンダイ」の名札 ②もっと大ブームだった感じを出す
    ②のために足したもの：左の箱のうしろに黄色い光、ギザギザの札「大ブーム！」、箱にむらがる猫たち、飛ぶたまごっち、きらきら、札を「2年半で4000万個 売れたのに」に"""
    img = Image.open(os.path.join(B6, "bg_blue.png")).convert("RGBA").resize((W, H), Image.LANCZOS)
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse((-220, -40, 640, 700), fill=(255, 214, 0, 235))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(70)))
    TK.put(img, pic("key.jpg", w=560, edge=6), (W - 572) // 2 + 30, 8)
    boxes(img, 850, 420, 9, 150)
    # むらがる猫たち（箱とまん中の猫の間）
    for name, hh, x, y, fl in ((K6.KIT, 150, 462, 268, False), (K6.HAM, 190, 300, 356, False), (K6.EXC, 200, 420, 376, False)):
        c = cat(name, hh, flip=fl)
        img.alpha_composite(c, (x, y))
    c = cat(K6.PANIC, 450)
    img.alpha_composite(c, ((W - c.width) // 2 + 60, 190))
    TK.put(img, pic("pack1.jpg", h=430, rot=7), 14, 142)
    img.alpha_composite(seal(["完売"], 176), (244, 132))
    img.alpha_composite(burst("大ブーム！", 350, 150), (4, 0))
    # 飛ぶたまごっち・きらきら・ハート
    tama = Image.open(os.path.join(B6, "tama_cut.png")).convert("RGBA")
    for wv, x, y, r in ((120, 965, 10, 14), (96, 1090, 70, -12)):
        q = tama.resize((wv, int(tama.height * wv / tama.width)), Image.LANCZOS).rotate(r, expand=True, resample=Image.BICUBIC)
        TK.put(img, q, x, y)
    sp, ht = N.emoji("\u2728", 90), N.emoji("\u2764", 64)
    for x, y in ((330, 120), (212, 300), (10, 520), (1180, 20)):
        img.alpha_composite(sp, (x, y))
    for x, y in ((392, 322), (548, 236)):
        img.alpha_composite(ht, (x, y))
    img.alpha_composite(seal(["返品"], 170, fill=(40, 40, 60), ink=(255, 255, 255), rot=10), (1090, 170))
    role(img, "バンダイ", W / 2 + 62, 398)
    title(img, "たまごっちで60億円の損", RED, "2年半で4000万個 売れたのに", NAVY)
    img.convert("RGB").save(os.path.join(T.HERE, "thumbs", "news_06_thumb_final.png"))


if __name__ == "__main__":
    j1(); j2(); j3(); jfinal()
