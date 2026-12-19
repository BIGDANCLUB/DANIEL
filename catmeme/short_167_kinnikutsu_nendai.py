"""ショート167：40代の筋肉痛が来るまでの日数（world_short.py）。約33秒。

python3 catmeme/short_167_kinnikutsu_nendai.py → out/short_167_kinnikutsu_nendai.mp4
- 12/3 ユーザー指定：20代vs40代ではなく、40代だけ
- 12/5 ユーザー指定：左右くらべには戻さない。40代だけのまま、字幕・札・見出しの位置などは比較動画と同じにする
  （split の one=True：見出し「40代」はまん中、猫はまん中に1匹、字幕は猫の下のまん中に赤い字・仕切り線なし）
- 12/5 ユーザー指定：始まってすぐ、いちばんの見せ場（5日後）をエフェクト激しく（hype）・全体のスピード感を上げる
- 札は運動してからの日数。ネタ全振り。※よくあるイメージです（人によって違います）
"""
import os

import world_short as Wd

ST = 'bg02_room'
ROWS = [   # (札, 猫, 字幕)
    ("当日の夜", "stare_lying_tabby_cat", "まだ余裕で\n元気"),
    ("翌朝", "smug_squint_bicolor_cat", "若いって\nいいね"),
    ("翌日の昼", "huh_huh_cat", "まだ来ない\n…ふふん"),
    ("2日後", "scream_standing_marmot", "来た"),
    ("3日後", "sad_black_dog", "くしゃみで\n全身が痛い"),
    ("5日後", "confused_i_dont_know_cat", "何の筋肉痛か\n思い出せない"),
    ("1週間後", "sad_banana_cat_cry", "まだ\nロボット歩き"),
    ("2週間後", "stand_real_sheep", "治ったと思ったら\n寝違えた"),
    ("本音", "snore_snoring_dog", "運動は\n年1回まで"),
]
HOOK = 5   # 冒頭に先出しする見せ場（5日後）


def one(tag, cat=None, cap=None, dur=1.0, se=None):
    c = Wd.split(ST, tag, right=cat, cap=cap, cap_side="R", sound="R", dur=dur, se=se, cap_full=True)
    c.update(one=True, blur=9, band_y=0, tag_y=460, heads=("", "40代"), free_len=True)
    for q in c["cats"]:
        q.update(x=540, h=640, w=820)   # まん中に1匹（比較動画の猫より少し大きめ・下はそろえる）
    return c


def cuts():
    out = []
    tag, cat, cap = ROWS[HOOK]
    out.append(dict(one(tag, cat, cap, dur=2.4, se="explosion_chudoon"), hype=True))
    for i, (tag, cat, cap) in enumerate(ROWS):
        big = i >= len(ROWS) - 4
        out.append(one(tag, dur=0.7, se="explosion_chudoon" if big else "pi"))
        out.append(one(tag, cat, cap, dur=2.6, se="don_hit"))
    return out


if __name__ == "__main__":
    Wd.run(cuts(), Wd.rich_band([("{y}40代の", 96, Wd.BLACK, 95), ("{y}筋肉痛が来るまでの日数", 90, Wd.BLACK, 245)], 0, 330),
           os.path.join(Wd.HERE, "out", "short_167_kinnikutsu_nendai.mp4"), os.path.join(Wd.HERE, "out", "short_167_kinnikutsu_nendai_preview"))
