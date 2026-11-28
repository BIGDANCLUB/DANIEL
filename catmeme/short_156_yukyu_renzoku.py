"""ショート156：日本vs世界　有給の連続日数への反応（world_short.py・段階でくらべる型・11/28 ユーザー指定）。59.9秒。

python3 catmeme/short_156_yukyu_renzoku.py → out/short_156_yukyu_renzoku.mp4
- 11/28 自分のチャンネル分析：伸びるのは「全員に自分の数字がある」×「札が時間・気温などの段階」
- 11/28 伸びた動画の字幕の書き方に合わせる＝短い言い切りと具体的な行動の対比、段階が進むほど極端、最後は札をひねって（失神）とスマホ猫と踊る猫
- 11/28 ユーザー指定：コメントを増やすため、字幕は極端かつ具体的でウケ狙い（iPhone18ProMAX のように）
- 右＝世界、左＝日本。※よくあるイメージです（国や人によって違います）
- Wd.vs_rows（少し前の形・左に移っても右の字幕は残す・右の字幕は赤）。どの地域・国・人もけなさない
"""
import os

import world_short as Wd

ST = 'bg45_airport_arrival'


def cuts():
    # (札, 右の猫, 右の字幕, 左の猫, 左の字幕)
    rows = [
        ('1日', 'stare_interviewer_cat', 'ふつう', 'work_typing_cat', '理由を\n3行で提出'),
        ('3日', 'flip_emo_cat_hair', '短い', 'scream_phone_orange_cat', '3日目に\n上司からLINE'),
        ('1週間', 'dance_edm_cat', 'やっと\n休みらしく', 'money_counting_cream_cat', 'お土産を\n20個買う'),
        ('2週間', 'drive_driving_cat', '家族で\nキャンプ', 'confused_i_dont_know_cat', '机が\nなくなってる'),
        ('3週間', 'dance_orange_gray_cats', 'バカンス\n本番', 'sad_black_dog', '送別会の\n準備が始まる'),
        ('1か月', 'stare_aloha_gray_cat', '南フランスで\n日焼け', 'despair_dramatic_kitten', 'Slack\n未読999+'),
        ('2か月', 'eat_chips_cat', 'まあ\n長いほう', 'scream_standing_marmot', '人事に\n呼び出し'),
        ('3か月', 'rizz_cat_rizz', '育休なら\nふつう', 'sad_banana_cat_cry', '席に\n新人が座ってる'),
        ('0日', 'blank_black_cat_zoning_out', '（失神）', 'dance_filmed_by_gray_cat', '有給？\n都市伝説でしょ'),
    ]
    return Wd.vs_rows(ST, rows, heads=('日本', '世界'))


if __name__ == "__main__":
    Wd.run(cuts(), Wd.rich_band([("{y}日本vs世界", 96, Wd.BLACK, 95), ("{y}有給の連続日数への反応", 90, Wd.BLACK, 245)], 0, 330),
           os.path.join(Wd.HERE, "out", "short_156_yukyu_renzoku.mp4"), os.path.join(Wd.HERE, "out", "short_156_yukyu_renzoku_preview"))
