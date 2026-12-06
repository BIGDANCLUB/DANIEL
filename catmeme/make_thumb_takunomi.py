"""自堕落シリーズ #31 宅飲み豪遊のサムネ（12/6）。府中（make_thumb_fuchu）と同じ文字の形。

python3 catmeme/make_thumb_takunomi.py → thumbs/jidaraku_31_takunomi_thumb_final.png
- 12/6 ユーザー指定（分析の1〜3）：背景は夜の部屋（場所が一瞬でわかる）・手前に料理を大きく並べて猫で隠さない・
  刺身に大きな「半額」シール・タイトルは「スーパーのつまみで宅飲み豪遊」
- 猫：t_cat_takunomi.png（おちょこを掲げて笑う猫・ユーザー提供・背景なし）
"""
import os

import cv2
import numpy as np
from PIL import Image, ImageDraw

import make_thumb_fuchu as F
import make_thumb_short_ref as S

T = F.T
D = os.path.join(T.HERE, "backgrounds", "jidaraku", "31_takunomi")
S.BGS.insert(0, D)
S.BGS.insert(0, os.path.join(T.HERE, "backgrounds", "jidaraku", "home2"))
CAT = os.path.join(D, "t_cat_takunomi.png")


def cutout(name, w, rng=30):
    """白い背景の写真から、ふちから続く白だけを抜く。"""
    im = np.array(Image.open(os.path.join(D, name + ".png")).convert("RGB"))
    h0, w0 = im.shape[:2]
    mask = np.zeros((h0 + 2, w0 + 2), np.uint8)
    work = im.copy()
    for x, y in ((0, 0), (w0 - 1, 0), (0, h0 - 1), (w0 - 1, h0 - 1), (w0 // 2, 0), (0, h0 // 2), (w0 - 1, h0 // 2), (w0 // 2, h0 - 1)):
        if mask[y + 1, x + 1] == 0 and im[y, x].min() > 225:   # 白い背景と、その影（少し灰色）まで、つながっている所を抜く
            cv2.floodFill(work, mask, (x, y), (0, 0, 0), (rng,) * 3, (rng,) * 3, cv2.FLOODFILL_MASK_ONLY | cv2.FLOODFILL_FIXED_RANGE | (255 << 8) | 8)
    a = np.where(mask[1:-1, 1:-1] > 0, 0, 255).astype(np.uint8)
    a = cv2.erode(a, np.ones((3, 3), np.uint8))
    a = cv2.GaussianBlur(a, (5, 5), 0)
    out = Image.fromarray(np.dstack([im, a]))
    out = out.crop(out.getbbox())
    return out.resize((w, int(out.height * w / out.width)), Image.LANCZOS)


def shadow(im, off=10, blur=14, alpha=110):
    from PIL import ImageFilter
    a = im.split()[3].point(lambda v: alpha if v > 10 else 0)
    sh = Image.new("RGBA", (im.width + 60, im.height + 60), (0, 0, 0, 0))
    sh.paste(Image.new("RGBA", im.size, (0, 0, 0, 255)), (30 + off, 30 + off), a)
    return sh.filter(ImageFilter.GaussianBlur(blur))


def put(img, im, x, y, sh=True):
    if sh:
        s = shadow(im)
        img.alpha_composite(s, (int(x - 30), int(y - 30)))
    img.alpha_composite(im, (int(x), int(y)))


def sticker(d=190):
    """スーパーの値引きシール（黄色い丸に赤い「半額」）。"""
    im = Image.new("RGBA", (d, d), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    dr.ellipse((4, 4, d - 4, d - 4), fill=(255, 214, 0, 255), outline=(230, 40, 40, 255), width=7)
    t = F.text_img("半額", int(d * 0.36), (225, 25, 30), edge=(255, 214, 0), st=1, shadow=False)
    im.alpha_composite(t, ((d - t.width) // 2, (d - t.height) // 2 + 2))
    return im.rotate(-14, expand=True, resample=Image.BICUBIC)


def final(name="jidaraku_31_takunomi_thumb_final.png", title="スーパーのつまみで宅飲み豪遊", col=F.RED, tag="30代独身男性"):
    img = T.fill_photo("h04_room_night", T.W, T.H, cy=0.45)
    # 奥：日本酒の瓶（右）
    put(img, cutout("f_sake", 150), 900, 150)
    # 猫（料理の奥に立つ）
    cat = Image.open(CAT).convert("RGBA")
    ch = 560
    cat = cat.crop((0, 0, cat.width, int(cat.height * 0.72)))
    cat = cat.resize((int(cat.width * ch / cat.height), ch), Image.LANCZOS)
    img.alpha_composite(cat, ((T.W - cat.width) // 2 + 10, 40))
    # 手前：刺身（左・大きく）と合鴨（右）と鶏皮（右奥）
    put(img, cutout("f_torikawa", 250), 1015, 215)
    put(img, cutout("f_kamo", 340, 20), 880, 360)
    sa = cutout("f_sashimi", 470, 48)
    put(img, sa, 20, 250)
    st = sticker(200)
    img.alpha_composite(st, (300, 190))
    # 文字（府中と同じ形）
    big = F.text_img(title, 118, col, width=T.W - 150)
    if big.width > T.W - 40:
        k = (T.W - 40) / big.width
        big = big.resize((int(big.width * k), int(big.height * k)), Image.LANCZOS)
    by = T.H - big.height - 6
    t = F.text_img(tag, 52, (255, 255, 255), edge=col, st=1, shadow=False)
    box = Image.new("RGBA", (t.width + 60, t.height + 28), col + (255,))
    ImageDraw.Draw(box).rectangle((5, 5, box.width - 6, box.height - 6), outline=(255, 255, 255, 255), width=3)
    box.alpha_composite(t, (30, 14))
    img.alpha_composite(box, ((T.W - box.width) // 2, by - box.height + 10))
    img.alpha_composite(big, ((T.W - big.width) // 2, by))
    T.save(img, name)


if __name__ == "__main__":
    final()
