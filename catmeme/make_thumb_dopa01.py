"""ドパドパ寸劇 #1「市長、子猫に落ちる」のサムネ 3案（12/21 ユーザー指定：自堕落シリーズを参考に）。

python3 catmeme/make_thumb_dopa01.py → thumbs/dopa_01_shichou_thumb_c1〜c3.png
自堕落シリーズ（make_thumb_fuchu.one）と同じ作り：場所の絵を全面・猫をまん中に大きく・まん中より下に色つきの札・
いちばん下に太い明朝の大きなタイトル（色つき＋白い太いふち＋影）・右上に白い吹き出しの一言
猫の切り抜きは動画と同じ素材から作る（backgrounds/dopa/01/t_cat_*.png）
"""
import os

import numpy as np
from PIL import Image

import dopa as D
import make_thumb_fuchu as F
import make_thumb_short_ref as S

B = os.path.join(D.HERE, "backgrounds")
OUT = os.path.join(B, "dopa", "01")
for d in ("dopa/01", "31_escon", "30_ohtani", "jidaraku/home2", "16_tenchim"):
    S.BGS.insert(0, os.path.join(B, d))


def cutout(name, t, fname, h=1000):
    """動画と同じ素材の猫を、白ふちつきで切り抜いて保存する（dopa の絵は BGR・0〜1）。"""
    img, a = D.cat_frame(name, t, h)
    rgb = (np.clip(img, 0, 1) * 255).astype(np.uint8)[..., ::-1]
    al = (np.clip(a, 0, 1) * 255).astype(np.uint8)
    im = Image.fromarray(np.dstack([rgb, al]), "RGBA")
    im = im.crop(im.getbbox())
    p = os.path.join(OUT, fname)
    im.save(p)
    return p


def main():
    kit = cutout("meow_gray_white_kitten", 1.2, "t_cat_kitten.png")
    dere = cutout("happy_hamster_open_arms", 1.0, "t_cat_shichou_dere.png")
    komaru = cutout("confused_i_dont_know_cat", 0.8, "t_cat_shichou_komaru.png")
    # 案1：市長室に子猫・赤
    F.one("dopa_01_shichou_thumb_c1.png", "市長、子猫に落ちる。", F.RED, tag="岡山県総社市", bubble="里親募集のはずが…",
          bg="bg31_city_meeting", cat_path=kit, crop=1.0, ch=640, cat_y=60)
    # 案2：記者会見で悩む市長・緑
    F.one("dopa_01_shichou_thumb_c2.png", "市長、いまは悩み中です", F.GREEN, tag="4万いいねの子猫", bubble="もう家族会議です",
          bg="bg30_press_room", cat_path=komaru, crop=1.0, ch=660, cat_y=40)
    # 案3：家でデレデレの市長・ピンク
    F.one("dopa_01_shichou_thumb_c3.png", "子猫、市長の家族になる", F.PINK, tag="総社市長の保護猫", bubble="名前はニャアちゃん",
          bg="h03_room_evening", cat_path=dere, crop=1.0, ch=660, cat_y=40)


if __name__ == "__main__":
    main()
