"""自堕落シリーズ #30 串カツ田中のサムネ（12/1）。府中（make_thumb_fuchu.one）と同じ形。

python3 catmeme/make_thumb_kushikatsu.py → thumbs/jidaraku_30_kushikatsu_thumb_final.png
猫の絵は backgrounds/jidaraku/30_kushikatsu/t_cat_kushikatsu.png（ユーザー提供・背景なし）。届くまでは府中の猫で仮に作る
"""
import os

import make_thumb_fuchu as F
import make_thumb_short_ref as S

D = os.path.join(F.T.HERE, "backgrounds", "jidaraku", "30_kushikatsu")
S.BGS.insert(0, D)
CAT = os.path.join(D, "t_cat_kushikatsu.png")


def final():
    F.one("jidaraku_30_kushikatsu_thumb_final.png", "串カツ田中でチンチロ", F.RED, tag="30代ギャン中", bg="kt01_front",
          cat_path=CAT if os.path.exists(CAT) else None, cy=0.4)


if __name__ == "__main__":
    final()
