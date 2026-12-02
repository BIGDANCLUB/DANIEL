"""ショート164：日本vs世界　「お疲れ様です」の回数（world_short.py・段階でくらべる型・12/2 ユーザー指定：既存型の候補）。59.9秒。

python3 catmeme/short_164_otsukare.py → out/short_164_otsukare.mp4
- 11/28 自分のチャンネル分析：伸びるのは「全員に自分の数字がある」×「札が時間・気温などの段階」
- 11/28 伸びた動画の字幕の書き方に合わせる＝短い言い切りと具体的な行動の対比、段階が進むほど極端、最後は札をひねって（失神）とスマホ猫と踊る猫
- 11/28 ユーザー指定：コメントを増やすため、字幕は極端かつ具体的でウケ狙い（iPhone18ProMAX のように）
- 右＝世界、左＝日本。札は1日に「お疲れ様です」を言う回数。ネタ全振り。※よくあるイメージです（国や人によって違います）
- Wd.vs_rows（少し前の形・左に移っても右の字幕は残す・右の字幕は赤）。どの地域・国・人もけなさない
"""
import os

import world_short as Wd

ST = 'bg25_office_desk'


def cuts():
    # (札, 右の猫, 右の字幕, 左の猫, 左の字幕)
    rows = [
        ('1回', 'stare_interviewer_cat', 'Hi', 'work_typing_cat', '朝イチで\nお疲れ様です'),
        ('3回', 'huh_huh_cat', '疲れてないよ？', 'call_customer_service_cat', '電話の\n第一声も'),
        ('5回', 'flip_emo_cat_hair', 'もう帰ったら？', 'peek_what_happen_cat', 'すれ違うたびに\n会釈つき'),
        ('10回', 'confused_i_dont_know_cat', '病院\n行く？', 'read_book_orange_kitten', 'メールの\n書き出し全部'),
        ('20回', 'eat_chips_cat', '口ぐせ？', 'meow_gray_white_kitten', 'エレベーターで\n社長に'),
        ('50回', 'surprise_big_pupils_cat', '呪文？', 'sad_black_dog', '休みの日に\n家族にも'),
        ('100回', 'scream_standing_marmot', 'ギネス\n申請する', 'stare_lying_tabby_cat', '寝言で\nお疲れ様です'),
        ('定時後', 'dance_edm_cat', 'もう家', 'despair_dramatic_kitten', 'お先に\n失礼します\n（言えない）'),
        ('退職日', 'blank_black_cat_zoning_out', '（失神）', 'dance_filmed_by_gray_cat', '本当に\nお疲れ様でした'),
    ]
    return Wd.vs_rows(ST, rows, heads=('日本', '世界'))


if __name__ == "__main__":
    Wd.run(cuts(), Wd.rich_band([("{y}日本vs世界", 96, Wd.BLACK, 95), ("{y}「お疲れ様です」の回数", 90, Wd.BLACK, 245)], 0, 330),
           os.path.join(Wd.HERE, "out", "short_164_otsukare.mp4"), os.path.join(Wd.HERE, "out", "short_164_otsukare_preview"))
