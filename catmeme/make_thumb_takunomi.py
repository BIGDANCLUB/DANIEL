"""自堕落シリーズ #31 宅飲み豪遊のサムネ（12/6）。府中（make_thumb_fuchu.one）と同じ形。

python3 catmeme/make_thumb_takunomi.py → thumbs/jidaraku_31_takunomi_thumb_final.png
猫の絵は backgrounds/jidaraku/31_takunomi/t_cat_takunomi.png（ユーザー提供・背景なし）。届くまでは府中の猫で仮に作る
"""
import os

import make_thumb_fuchu as F
import make_thumb_short_ref as S

D = os.path.join(F.T.HERE, "backgrounds", "jidaraku", "31_takunomi")
S.BGS.insert(0, D)
S.BGS.insert(0, os.path.join(F.T.HERE, "backgrounds", "jidaraku", "home2"))
CAT = os.path.join(D, "t_cat_takunomi.png")


def final():
    F.one("jidaraku_31_takunomi_thumb_final.png", "日曜日、宅飲み豪遊", F.RED, tag="30代独身男性", bg="h04_room_night",
          cat_path=CAT if os.path.exists(CAT) else None, cy=0.4, crop=0.78, ch=620, cat_y=10)


if __name__ == "__main__":
    final()
