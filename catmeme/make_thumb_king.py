"""サムネの「焼肉きんぐ型」（12/30 ユーザー指定「サムネは今後焼肉キングの動画のサムネと同じ構造にする」）。

もとは 自堕落 #1「休日に1人焼肉きんぐ」（make_thumb_jidaraku.py の yakiniku_b）。構造は4つだけ：
  1. 背景：その話がひと目で分かる写真を、画面いっぱいに1枚
  2. 猫：1匹だけ、真ん中に大きく
  3. 小さい字：猫の胸のあたりに、白い明朝＋黒ふちで短く（だれ・いつ）
  4. 題名：下に白い角丸の帯、赤い明朝のデカ字を1行（10字前後）
ほかの物（札・シール・吹き出し・複数の猫・国旗）は足さない。

python3 catmeme/make_thumb_king.py        → thumbs/news_07_thumb_k.png, news_08_thumb_k.png（背景は仮：写真が届いたら差し替える）
"""
import os
import sys

from PIL import Image, ImageDraw

import make_thumb_long_ref as T
from make_thumb_jidaraku import serif_text

RED = (210, 40, 30)


def _bg(src, cx=0.5, zoom=1.0, cy=0.5):
    """背景：名前（backgrounds の中の絵）か、写真のファイルのパス"""
    if not os.path.exists(src):
        return T.fill_photo(src, T.W, T.H, cx, zoom, cy)
    im = Image.open(src).convert("RGB")
    k = max(T.W / im.width, T.H / im.height) * zoom
    im = im.resize((int(im.width * k) + 1, int(im.height * k) + 1), Image.LANCZOS)
    x0, y0 = int((im.width - T.W) * cx), int((im.height - T.H) * cy)
    return im.crop((x0, y0, x0 + T.W, y0 + T.H)).convert("RGBA")


def king(out, bg, cat, label, title, t=0.6, cat_h=540, cat_x=640, cx=0.5, zoom=1.0, cy=0.5, flip=False, size=140, col=RED):
    """焼肉きんぐ型のサムネを1枚作る。title は1行（長いと自動で小さくなる）"""
    img = _bg(bg, cx, zoom, cy)
    T.put_cat(img, cat, t, cat_x, 560, cat_h, flip)
    if label:
        small = serif_text(label, 54, T.WHITE, 7, T.BLACK, 600)
        img.alpha_composite(small, (int(cat_x - small.width / 2), 455))
    big = serif_text(title, size, col, 0, T.WHITE, T.W - 90)
    box = Image.new("RGBA", (T.W - 30, big.height + 40), (0, 0, 0, 0))
    ImageDraw.Draw(box).rounded_rectangle((0, 0, box.width - 1, box.height - 1), 36, fill=(255, 255, 255, 245))
    box.alpha_composite(big, ((box.width - big.width) // 2, 20))
    img.alpha_composite(box, (15, T.H - box.height - 12))
    T.save(img, out)
    return img


if __name__ == "__main__":
    only = sys.argv[1:]
    P = os.path.join(T.HERE, "backgrounds", "news")
    if not only or "07" in only:   # コメ：写真（コメ売り場か田んぼ）が届いたら bg を差し替える
        f = os.path.join(P, "07_kome", "thumb_bg.jpg")
        king("news_07_thumb_k.png", f if os.path.exists(f) else "bg16_food_aisle", "stare_big_eyes_tabby_kitten", "過去最高から1年", "コメが1年で4割安")
    if not only or "08" in only:   # 消費税：写真（レジかレシート、外食の店）が届いたら bg を差し替える
        f = os.path.join(P, "08_shohizei", "thumb_bg.jpg")
        king("news_08_thumb_k.png", f if os.path.exists(f) else "bg47_ramen_shop", "surprise_big_pupils_cat", "外食は10%のまま", "食料品の消費税が1%に")
