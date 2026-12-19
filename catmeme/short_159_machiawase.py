"""ショート159：日本vs世界　待ち合わせに着く時間（world_short.py・段階でくらべる型・11/29 ユーザー指定：日本人の特徴と世界との差・ネタ全振り）。59.9秒。

python3 catmeme/short_159_machiawase.py → out/short_159_machiawase.mp4
- 11/28 自分のチャンネル分析：伸びるのは「全員に自分の数字がある」×「札が時間・気温などの段階」
- 11/28 伸びた動画の字幕の書き方に合わせる＝短い言い切りと具体的な行動の対比、段階が進むほど極端、最後は札をひねって（失神）とスマホ猫と踊る猫
- 11/28 ユーザー指定：コメントを増やすため、字幕は極端かつ具体的でウケ狙い（iPhone18ProMAX のように）
- 11/29 ユーザー修正：1時間前 時間間違えた？／5分前 時間ちょうど／30分遅れ ガチ目に怒られる・Hi／1時間遅れ 逆に心配される・Hi!!／前日→2時間遅れ 流石にちょっと怒られる・二次会行こうぜ！（スマホ猫と踊る猫）
- 右＝世界、左＝日本。札は待ち合わせの何分前に着くか（後半は遅れ）。ネタ全振り。※よくあるイメージです（国や人によって違います）
- Wd.vs_rows（少し前の形・左に移っても右の字幕は残す・右の字幕は赤）。どの地域・国・人もけなさない
"""
import os

import world_short as Wd

ST = 'bg54_station_crowd_map'


def cuts():
    # (札, 右の猫, 右の字幕, 左の猫, 左の字幕)
    rows = [
        ('1時間前', 'confused_i_dont_know_cat', '時間\n間違えた？', 'eat_pop_cat', 'カフェで\n時間をつぶす'),
        ('30分前', 'huh_huh_cat', '何してるの？', 'walk_white_duck', '下見で\n駅を2周'),
        ('15分前', 'flip_emo_cat_hair', '早すぎ', 'stare_big_eyes_tabby_kitten', '相手も\nもう来てた'),
        ('5分前', 'sleep_sleeping_cat', 'まだ家で\nシャワー', 'scream_phone_orange_cat', '時間\nちょうど'),
        ('ちょうど', 'joy_happy_happy_happy_cat', '早いね！', 'sad_banana_cat_cry', '実質\n遅刻'),
        ('5分遅れ', 'stare_aloha_gray_cat', 'まだ早い', 'money_counting_orange_cat', 'LINEで\n謝罪文3行'),
        ('30分遅れ', 'dance_orange_gray_cats', 'Hi', 'glare_disgusted_cat', 'ガチ目に\n怒られる'),
        ('1時間遅れ', 'ride_kitten_bike', 'Hi!!', 'stand_real_sheep', '逆に心配\nされる'),
        ('2時間遅れ', 'scold_talking_cats_close', '流石に\nちょっと\n怒られる', 'dance_filmed_by_gray_cat', '二次会\n行こうぜ！'),
    ]
    return Wd.vs_rows(ST, rows, heads=('日本', '世界'))


if __name__ == "__main__":
    Wd.run(cuts(), Wd.rich_band([("{y}日本vs世界", 96, Wd.BLACK, 95), ("{y}待ち合わせに着く時間", 90, Wd.BLACK, 245)], 0, 330),
           os.path.join(Wd.HERE, "out", "short_159_machiawase.mp4"), os.path.join(Wd.HERE, "out", "short_159_machiawase_preview"))
