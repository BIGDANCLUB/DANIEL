"""ドパドパ寸劇 #1「市長、子猫に落ちる」のサムネ（12/21）。文字は自堕落シリーズと同じ（make_thumb_fuchu.text_img）。

python3 catmeme/make_thumb_dopa01.py → thumbs/dopa_01_shichou_thumb.png
- 背景：市長室＋集中線。左にデレデレの市長（猫）、右に子猫を大きく
- 文字：上に大きく「市長、子猫に落ちる。」、左上に札「岡山県総社市」、右下に「4万いいね」
"""
import os

import numpy as np
from PIL import Image, ImageDraw

import dopa as D
import make_thumb_fuchu as F

T = F.T
BG = os.path.join(D.HERE, "backgrounds", "31_escon", "bg31_city_meeting.png")


def base():
    """動画と同じ描き方で絵を作る（集中線・猫の白ふち）。dopa の絵は BGR・0〜1。"""
    out = D.bg_img(BG).copy()
    col, al = D.rays(0.0)
    out = out * (1 - al) + col * al
    for name, h, cx, flip in (("happy_hamster_open_arms", 820, 470, False), ("meow_gray_white_kitten", 1050, 1490, False)):
        img, a = D.cat_frame(name, 1.2, h, flip)
        ys = np.where((a > 0.4).any(1))[0]          # 見えている所の下の端を画面の下にそろえる
        D.I.over(out, img, a, int(cx - a.shape[1] / 2), D.H - int(ys.max()) + 20)
    rgb = (np.clip(out, 0, 1) * 255).astype(np.uint8)[..., ::-1]
    return Image.fromarray(np.ascontiguousarray(rgb)).resize((T.W, T.H), Image.LANCZOS).convert("RGBA")


def tag(text, col, size=64):
    t = F.text_img(text, size, (255, 255, 255), edge=col, st=1, shadow=False)
    box = Image.new("RGBA", (t.width + 64, t.height + 34), col + (255,))
    ImageDraw.Draw(box).rectangle((5, 5, box.width - 6, box.height - 6), outline=(255, 255, 255, 255), width=4)
    box.alpha_composite(t, (32, 17))
    return box


def main(name="dopa_01_shichou_thumb.png"):
    im = base()
    t1 = F.text_img("市長、子猫に落ちる。", 150, F.RED)
    if t1.width > T.W - 30:
        t1 = t1.resize((T.W - 30, int(t1.height * (T.W - 30) / t1.width)), Image.LANCZOS)
    im.alpha_composite(t1, ((T.W - t1.width) // 2, 92))
    im.alpha_composite(tag("岡山県総社市", F.RED, 54), (24, 18))
    b = tag("4万いいね", (230, 120, 0), 70)
    im.alpha_composite(b, ((T.W - b.width) // 2 + 40, T.H - b.height - 30))
    T.save(im, name)


if __name__ == "__main__":
    main()
