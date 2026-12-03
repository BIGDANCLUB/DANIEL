"""ショート167：40代の筋肉痛が来るまでの日数（world_short.py・12/3 ユーザー指定：画面いっぱいを使って40代だけ）。59.9秒。

python3 catmeme/short_167_kinnikutsu_nendai.py → out/short_167_kinnikutsu_nendai.mp4
- 12/3 ユーザー指定：20代vs40代ではなく、40代だけを画面いっぱいに（1匹を大きく・字幕も大きく）
- 札は運動してからの日数。段階ごとに「札と猫が出る（ドン）→ 字幕」。ネタ全振り
- ※よくあるイメージです（人によって違います）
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


def cuts():
    d = 59.9 / len(ROWS)
    out = []
    for i, (tag, cat, say) in enumerate(ROWS):
        out.append(Wd.solo(ST, tag, None, cat, dur=1.2, se="explosion_chudoon" if i >= len(ROWS) - 4 else "pi", scale=1.15))
        out.append(Wd.solo(ST, tag, say, cat, dur=d - 1.2, se="don_hit", scale=1.15, keep_cat=True))
    return out


if __name__ == "__main__":
    Wd.run(cuts(), Wd.rich_band([("{y}40代の", 96, Wd.BLACK, 95), ("{y}筋肉痛が来るまでの日数", 90, Wd.BLACK, 245)], 0, 330),
           os.path.join(Wd.HERE, "out", "short_167_kinnikutsu_nendai.mp4"), os.path.join(Wd.HERE, "out", "short_167_kinnikutsu_nendai_preview"))
