"""自堕落シリーズ #29 府中競馬場のサムネ（12/1 ユーザー提供の参考サムネ5枚の作り：新しいチャンネル用）。

python3 catmeme/make_thumb_fuchu.py → thumbs/jidaraku_29_fuchu_thumb_c1〜c3.png
参考の作り：場所の写真を全面・猫をまん中に大きく（上半身・画面の下までの大きさ）・
まん中より少し下に色つきの札（白い文字「30代独身男」）・いちばん下に太い明朝の大きなタイトル（色つき＋白い太いふち＋影）・
ときどき右上に白い吹き出しの一言
"""
import os

from PIL import Image, ImageDraw, ImageFilter

import jidaraku as J
import make_thumb_long_ref as T
import make_thumb_short_ref as S

D = os.path.join(T.HERE, "backgrounds", "jidaraku", "22_keiba")
S.BGS.insert(0, D)
CAT = os.path.join(D, "t_cat_keiba.png")
RED, GREEN, PINK = (220, 30, 45), (25, 120, 90), (225, 40, 120)


def text_img(t, size, fill, edge=(255, 255, 255), st=None, shadow=True, width=None):
    """width を渡すと、文字数に余裕があるとき字と字の間をあけて横いっぱいに広げる（12/1 ユーザー指定）。"""
    f = J.font(size)
    st = st or max(6, int(size * 0.09))
    d0 = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
    ws = [d0.textlength(ch, font=f) for ch in t]
    nat = sum(ws)
    gap = 0.0
    if width and len(t) > 1 and nat < width:
        gap = min((width - nat) / (len(t) - 1), size * 0.6)
    w = int(nat + gap * (len(t) - 1))
    pad = st + 24 + int(size * 0.25)
    im = Image.new("RGBA", (w + pad * 2, int(size * 1.35) + pad * 2), (0, 0, 0, 0))

    def draw(d, fillc, sw):
        x = pad
        for ch, cw in zip(t, ws):
            d.text((x, pad), ch, font=f, fill=fillc, stroke_width=sw, stroke_fill=fillc if sw != st else edge + (255,))
            x += cw + gap
    if shadow:   # 白いふちの外側が淡く広がる（12/1 ユーザー指定：この強さで決定）
        gl = im.copy()
        draw(ImageDraw.Draw(gl), edge + (255,), st + int(size * 0.08))
        gl = gl.filter(ImageFilter.GaussianBlur(size * 0.07))
        gl.putalpha(gl.getchannel("A").point(lambda v: int(v * 0.5)))
        im.alpha_composite(gl)
    x = pad
    d = ImageDraw.Draw(im)
    for ch, cw in zip(t, ws):
        d.text((x, pad), ch, font=f, fill=fill + (255,), stroke_width=st, stroke_fill=edge + (255,))
        x += cw + gap
    return im.crop(im.getbbox())


def one(name, title, col, tag="30代独身男", bubble=None, bg="t_bg_race", cat_path=None, cy=0.45, crop=0.70, ch=700, cat_y=40):
    img = T.fill_photo(bg, T.W, T.H, cy=cy)
    cat = Image.open(cat_path or CAT).convert("RGBA")
    cat = cat.crop((0, 0, cat.width, int(cat.height * crop)))
    cat = cat.resize((int(cat.width * ch / cat.height), ch), Image.LANCZOS)
    img.alpha_composite(cat, ((T.W - cat.width) // 2, T.H - ch + cat_y))
    big = text_img(title, 118, col, width=T.W - 150)   # 12/1 ユーザー指定：字間をもう少しだけ狭く
    if big.width > T.W - 40:
        k = (T.W - 40) / big.width
        big = big.resize((int(big.width * k), int(big.height * k)), Image.LANCZOS)
    by = T.H - big.height - 6
    t = text_img(tag, 52, (255, 255, 255), edge=col, st=1, shadow=False)
    box = Image.new("RGBA", (t.width + 60, t.height + 28), col + (255,))
    ImageDraw.Draw(box).rectangle((5, 5, box.width - 6, box.height - 6), outline=(255, 255, 255, 255), width=3)
    box.alpha_composite(t, (30, 14))
    img.alpha_composite(box, ((T.W - box.width) // 2, by - box.height + 10))
    img.alpha_composite(big, ((T.W - big.width) // 2, by))
    if bubble:
        bt = text_img(bubble, 40, (40, 40, 40), st=1, shadow=False)
        bw, bh = bt.width + 50, bt.height + 40
        b = Image.new("RGBA", (bw + 30, bh + 30), (0, 0, 0, 0))
        d = ImageDraw.Draw(b)
        d.ellipse((0, 0, bw, bh), fill=(255, 255, 255, 245), outline=(60, 60, 60, 255), width=3)
        d.polygon([(bw * 0.25, bh - 12), (bw * 0.1, bh + 26), (bw * 0.4, bh - 8)], fill=(255, 255, 255, 245))
        b.alpha_composite(bt, ((bw - bt.width) // 2, (bh - bt.height) // 2))
        img.alpha_composite(b, (T.W - b.width - 40, 40))
    T.save(img, name)


def main():
    one("jidaraku_29_fuchu_thumb_c1.png", "日曜日、府中競馬場", RED)
    one("jidaraku_29_fuchu_thumb_c2.png", "たまに来ると、血が騒ぐ", GREEN, bubble="予算5,000円…のはず")
    one("jidaraku_29_fuchu_thumb_c3.png", "ひとり競馬場満喫", PINK, bubble="来週こそ取り返す")


if __name__ == "__main__":
    main()


def final():
    """12/1 ユーザー決定：案1（赤「日曜日、府中競馬場」）・猫は t_cat_keiba（2枚目の絵）。"""
    one("jidaraku_29_fuchu_thumb_final.png", "日曜日、府中競馬場", RED, tag="30代ギャン中")   # 12/1 ユーザー指定：札は「30代ギャン中」
