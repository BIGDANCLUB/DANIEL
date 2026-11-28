"""ショート157：日本vs世界　定時からの残業時間への反応（world_short.py・段階でくらべる型・11/28 ユーザー指定）。59.9秒。

python3 catmeme/short_157_zangyo_teiji.py → out/short_157_zangyo_teiji.mp4
- 11/28 自分のチャンネル分析：伸びるのは「全員に自分の数字がある」×「札が時間・気温などの段階」
- 11/28 伸びた動画の字幕の書き方に合わせる＝短い言い切りと具体的な行動の対比、段階が進むほど極端、最後は札をひねって（失神）とスマホ猫と踊る猫
- 11/28 ユーザー指定：コメントを増やすため、字幕は極端かつ具体的でウケ狙い（iPhone18ProMAX のように）
- 右＝世界、左＝日本。札は定時からの時間。※よくあるイメージです（国や会社によって違います）
- Wd.vs_rows（少し前の形・左に移っても右の字幕は残す・右の字幕は赤）。どの地域・国・人もけなさない
"""
import os

import world_short as Wd

ST = 'bg25_office_desk'


def cuts():
    # (札, 右の猫, 右の字幕, 左の猫, 左の字幕)
    rows = [
        ('0分', 'wave_waving_cat', '帰る', 'glare_disgusted_cat', '定時ダッシュは\n裏切り者'),
        ('10分', 'walk_white_duck', 'もう\n家にいる', 'peek_what_happen_cat', '帰るふりして\nトイレへ'),
        ('30分', 'huh_huh_cat', '残業？', 'stare_big_eyes_tabby_kitten', '上司の顔色を\n3回見る'),
        ('1時間', 'money_counting_orange_cat', '残業代\n1.25倍ね', 'blank_black_cat_zoning_out', 'みなし残業で\n0円'),
        ('2時間', 'call_customer_service_cat', '組合に\n相談', 'eat_pop_cat', '夕飯は\nカロリーメイト'),
        ('3時間', 'angry_aiming_cat', '弁護士を\n呼ぶ', 'meow_gray_white_kitten', 'コンビニ店員と\n顔なじみ'),
        ('5時間', 'surprise_big_pupils_cat', 'ニュースに\nなる', 'ride_kitten_bike', '終電ダッシュ\n200m'),
        ('終電後', 'scream_standing_marmot', '国が\n動く', 'sad_black_dog', 'タクシー代\n自腹1万円'),
        ('泊まり', 'despair_dramatic_kitten', '（失神）', 'dance_filmed_by_gray_cat', '寝袋が\nデスクの下に'),
    ]
    return Wd.vs_rows(ST, rows, heads=('日本', '世界'))


if __name__ == "__main__":
    Wd.run(cuts(), Wd.rich_band([("{y}日本vs世界", 96, Wd.BLACK, 95), ("{y}定時からの残業時間への反応", 90, Wd.BLACK, 245)], 0, 330),
           os.path.join(Wd.HERE, "out", "short_157_zangyo_teiji.mp4"), os.path.join(Wd.HERE, "out", "short_157_zangyo_teiji_preview"))
