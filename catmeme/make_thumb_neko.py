"""面白猫動画集のサムネ（12/21 ユーザー指定）。文字のフォント・白ふちは自堕落シリーズと同じ（make_thumb_fuchu.text_img）。

python3 catmeme/make_thumb_neko.py → thumbs/neko_matome_01_thumb.png
- 背景：ユーザー提供の画像（neko/thumb/src_yasei.png・おなかを見せる茶トラと見おろす猫）を画面いっぱいに
- 大きく2行で「野生は／忘れた」
"""
import os

from PIL import Image, ImageDraw, ImageEnhance

import make_thumb_fuchu as F

T = F.T
TAG = "面白猫動画集"
SRC = os.path.join(T.HERE, "neko", "thumb", "src_yasei.png")


def main(name="neko_matome_01_thumb.png", lines=("野生は", "忘れた"), col=F.RED, size=190):
    im = Image.open(SRC).convert("RGB")
    k = max(T.W / im.width, T.H / im.height)
    im = im.resize((int(im.width * k) + 1, int(im.height * k) + 1), Image.LANCZOS)
    x0, y0 = (im.width - T.W) // 2, int((im.height - T.H) * 0.35)
    im = im.crop((x0, y0, x0 + T.W, y0 + T.H))
    im = ImageEnhance.Sharpness(ImageEnhance.Color(im).enhance(1.15)).enhance(1.6).convert("RGBA")   # 元が小さい画像なので少しくっきりさせる
    # 2匹の顔を隠さない置き方：1行目は左上（カーテンと壁の所）、2行目は右下（見おろす猫の白い胸の所）
    t1, t2 = (F.text_img(ln, size, col) for ln in lines)
    im.alpha_composite(t1, (18, 4))
    im.alpha_composite(t2, (T.W - t2.width - 18, T.H - t2.height - 10))
    # 12/21 ユーザー指定：「面白猫動画集」をどこかに入れる → 自堕落シリーズの札と同じ形（色の箱に白い字）で左下に
    t = F.text_img(TAG, 62, (255, 255, 255), edge=col, st=1, shadow=False)
    box = Image.new("RGBA", (t.width + 64, t.height + 34), col + (255,))
    ImageDraw.Draw(box).rectangle((5, 5, box.width - 6, box.height - 6), outline=(255, 255, 255, 255), width=4)
    box.alpha_composite(t, (32, 17))
    im.alpha_composite(box, (24, T.H - box.height - 22))
    T.save(im, name)


if __name__ == "__main__":
    main()
