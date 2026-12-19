"""ショート156：日本vs世界　有給の連続日数への反応（world_short.py・段階でくらべる型・11/28 ユーザー指定）。59.9秒。

python3 catmeme/short_156_yukyu_renzoku.py → out/short_156_yukyu_renzoku.mp4
- 11/28 自分のチャンネル分析：伸びるのは「全員に自分の数字がある」×「札が時間・気温などの段階」
- 11/29 ユーザー再修正：3か月 日本はあほっぽい素材（狂ったように笑う犬）・0日 日本はスマホを扱う素材（スマホで撮る猫）
- 11/29 ユーザー修正：1日 フレックスでよくない？／3日 休み中に上司からLINE・普通／1週間 新婚旅行かな？・バカンスいいね！／2週間 社内がざわつく／3週間 転職の噂が流れる／1か月 Teams未読999+／2か月 GTA6発売日／3か月 モンハン発売日・育休なら短い方／0日 ソシャゲなら通勤中にできる・oh my goodness（筆記体）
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
        ('1日', 'stare_interviewer_cat', 'フレックスで\nよくない？', 'work_typing_cat', '理由を\n3行で提出'),
        ('3日', 'flip_emo_cat_hair', '普通', 'scream_phone_orange_cat', '休み中に\n上司から\nLINE'),
        ('1週間', 'dance_edm_cat', 'バカンス\nいいね！', 'money_counting_cream_cat', '新婚旅行\nかな？'),
        ('2週間', 'drive_driving_cat', '家族で\nキャンプ', 'confused_i_dont_know_cat', '社内が\nざわつく'),
        ('3週間', 'dance_orange_gray_cats', 'バカンス\n本番', 'sad_black_dog', '転職の噂が\n流れる'),
        ('1か月', 'stare_aloha_gray_cat', '南フランスで\n日焼け', 'despair_dramatic_kitten', 'Teams未読\n999+'),
        ('2か月', 'eat_chips_cat', 'まあ\n長いほう', 'scream_standing_marmot', 'GTA6\n発売日'),
        ('3か月', 'rizz_cat_rizz', '育休なら\n短い方', 'laugh_laughing_dog', 'モンハン\n発売日'),
        ('0日', 'blank_black_cat_zoning_out', '{fancyc}oh my\ngoodness', 'film_phone_orange_white_cats', 'ソシャゲなら\n通勤中に\nできる'),
    ]
    return Wd.vs_rows(ST, rows, heads=('日本', '世界'))


if __name__ == "__main__":
    Wd.run(cuts(), Wd.rich_band([("{y}日本vs世界", 96, Wd.BLACK, 95), ("{y}有給の連続日数への反応", 90, Wd.BLACK, 245)], 0, 330),
           os.path.join(Wd.HERE, "out", "short_156_yukyu_renzoku.mp4"), os.path.join(Wd.HERE, "out", "short_156_yukyu_renzoku_preview"))
