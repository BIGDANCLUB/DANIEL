"""ショート157：日本vs世界　定時からの残業時間への反応（world_short.py・段階でくらべる型・11/28 ユーザー指定）。59.9秒。

python3 catmeme/short_157_zangyo_teiji.py → out/short_157_zangyo_teiji.mp4
- 11/28 自分のチャンネル分析：伸びるのは「全員に自分の数字がある」×「札が時間・気温などの段階」
- 11/29 ユーザー再修正：定時前 上司「ちょっといい？」／0分 チャイム／10分 上司の纏う雰囲気・家族に連絡／30分 これ今日中ね・明日その分遅く出勤／5時間 最終退出はワクワク／終電後 すき家全メニュー制覇／泊まり 修学旅行みたい（3匹の子猫）・酒を持ち込みパーティー（踊る猫）
- 11/29 ユーザー修正：もっとあるあるな字幕に・最初に「定時前」を追加（10段）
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
        ('定時前', 'walk_white_duck', 'もう\nPC閉じてる', 'despair_dramatic_kitten', '上司\n「ちょっと\nいい？」'),
        ('0分', 'wave_waving_cat', '帰る', 'glare_disgusted_cat', 'なんか毎日\nチャイム鳴る\n時間があるな'),
        ('10分', 'ride_kitten_bike', '家族に\n「今帰ってる」\nと連絡', 'peek_what_happen_cat', '上司の纏う\n雰囲気が\n変わる'),
        ('30分', 'huh_huh_cat', '明日その分\n遅く出勤', 'stare_big_eyes_tabby_kitten', 'これ今日中ね'),
        ('1時間', 'money_counting_orange_cat', '残業代\n1.25倍ね', 'blank_black_cat_zoning_out', 'みなし残業で\n0円'),
        ('2時間', 'call_customer_service_cat', '組合に\n相談', 'eat_pop_cat', '夕飯は\nデスクで\nおにぎり'),
        ('3時間', 'angry_aiming_cat', '弁護士を\n呼ぶ', 'meow_gray_white_kitten', 'フロアの\n電気が\n半分消える'),
        ('5時間', 'surprise_big_pupils_cat', 'ニュースに\nなる', 'scream_phone_orange_cat', '最終退出は\n逆になんか\nワクワクする'),
        ('終電後', 'scream_standing_marmot', '国が\n動く', 'sad_black_dog', '会社1階の\nすき家\n全メニュー\n制覇済み'),
        ('泊まり', 'dance_edm_cat', '酒を持ち込み\nパーティー', 'dance_three_kittens', 'なんだか\n修学旅行\nみたい'),
    ]
    return Wd.vs_rows(ST, rows, heads=('日本', '世界'))


if __name__ == "__main__":
    Wd.run(cuts(), Wd.rich_band([("{y}日本vs世界", 96, Wd.BLACK, 95), ("{y}定時からの残業時間への反応", 90, Wd.BLACK, 245)], 0, 330),
           os.path.join(Wd.HERE, "out", "short_157_zangyo_teiji.mp4"), os.path.join(Wd.HERE, "out", "short_157_zangyo_teiji_preview"))
