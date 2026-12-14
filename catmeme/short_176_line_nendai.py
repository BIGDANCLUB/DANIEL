"""ショート176：20代vs40代 LINEの文面（world_short.py・段階でくらべる型・ネタ全振り）。約52秒。

python3 catmeme/short_176_line_nendai.py → out/short_176_line_nendai.mp4
- 12/14 ユーザー指定：ショート候補から 7（LINEの文面）。オチは「相手への返信」で「了解」のやつ（40代「了解しました😊👍💦」／20代「り」）
- 右＝40代（赤）、左＝20代（青）。40代が先に言う＝いつもの順
- 12/14 ユーザー修正：遅刻 20代「ごめん🙏電車が悪い🤣」／写真 40代「（指が写ってる）」を1行に／句読点 20代「なにその句読点怖すぎ」／
  返信 20代「り」はスマホ猫と踊る猫（ユーザー指定）
- 札だけの時間は短く・札の音はカードをめくる音・全体は短め（12/7）
- 最後の段はスマホ猫と踊る猫・（失神）を使わない（12/12 ルール）。字幕は極端かつ具体的。だれもけなさない
"""
import os

import world_short as Wd

ST = 'bg02_room'
TOTAL = 52.0


def cuts():
    # (札, 右＝40代の猫, 40代の字幕, 左＝20代の猫, 20代の字幕)
    rows = [
        ('おはよう', 'talk_orange_white_sitting_cat', 'おはようございます☀️\n今日も1日\nがんばりましょう！', 'blank_black_cat_zoning_out', '（既読だけ）'),
        ('遅刻の連絡', 'call_customer_service_cat', '大変申し訳ございません\n電車が遅延しており…', 'walk_white_duck', 'ごめん🙏\n電車が悪い🤣'),
        ('飲み会の誘い', 'think_chin_paw_orange_cat', '金曜日、もし\nご都合よければ\n一杯どうかな？😅', 'glare_disgusted_cat', '金曜むり'),
        ('誕生日', 'dance_three_kittens', 'お誕生日おめでとう🎂🎉\n素敵な1年に\nなりますように✨', 'eat_pop_cat', 'おめ'),
        ('写真を送る', 'stare_lying_tabby_cat', '（指が写ってる）', 'flip_emo_cat_hair', '（加工済み\n盛り盛り）'),
        ('スタンプ', 'dance_cute_dog', 'スタンプ\n5個連打', 'smug_squint_bicolor_cat', 'リアクション\nだけ'),
        ('句読点', 'stare_interviewer_cat', '句読点が\nちゃんとある。', 'scream_standing_marmot', 'なにその\n句読点\n怖すぎ'),
        ('夜中', 'sleepy_sleepy_cat', '夜分遅くに\n失礼します。', 'rizz_cat_rizz', '起きてる？'),
        ('相手への返信', 'happy_hamster_open_arms', '了解しました\n😊👍💦', 'dance_filmed_by_gray_cat', 'り'),
    ]
    cs = Wd.vs_rows(ST, rows, heads=('20代', '40代'))
    out = []
    for k in range(len(rows)):
        a, b, c = cs[3 * k: 3 * k + 3]
        if k > 0:
            if a.get("se") == ["pi"]:
                a["se"] = [{"f": "card_flip", "gain": -4}]
            out.append(dict(a, dur=0.35))
        out += [b, c]
    rest = [c for c in out if c["dur"] != 0.35]
    k = (TOTAL - 0.35 * (len(rows) - 1)) / sum(c["dur"] for c in rest)
    for c in rest:
        c["dur"] *= k
    out[0]["free_len"] = True
    return out


if __name__ == "__main__":
    Wd.run(cuts(), Wd.rich_band([("{y}20代vs40代", 96, Wd.BLACK, 95), ("{y}LINEの文面", 96, Wd.BLACK, 245)], 0, 330),
           os.path.join(Wd.HERE, "out", "short_176_line_nendai.mp4"), os.path.join(Wd.HERE, "out", "short_176_line_nendai_preview"))
