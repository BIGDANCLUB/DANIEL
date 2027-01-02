"""ショート165：20代vs40代　二日酔いが治るまでの時間（world_short.py・段階でくらべる型・12/2 ユーザー指定：既存型の候補）。59.9秒。

python3 catmeme/short_165_futsukayoi_nendai.py → out/short_165_futsukayoi_nendai.mp4
- 11/28 自分のチャンネル分析：伸びるのは「全員に自分の数字がある」×「札が時間・気温などの段階」
- 11/28 伸びた動画の字幕の書き方に合わせる＝短い言い切りと具体的な行動の対比、段階が進むほど極端、最後は札をひねって（失神）とスマホ猫と踊る猫
- 11/28 ユーザー指定：コメントを増やすため、字幕は極端かつ具体的でウケ狙い（iPhone18ProMAX のように）
- 右＝40代、左＝20代。札は飲み会の翌朝からの時間。忘年会シーズン。※よくあるイメージです（人によって違います）
- Wd.vs_rows（少し前の形・左に移っても右の字幕は残す・右の字幕は赤）。どの地域・国・人もけなさない
"""
import os

import world_short as Wd

ST = 'bg14_home_night'


def cuts():
    # (札, 右の猫, 右の字幕, 左の猫, 左の字幕)
    rows = [
        ('翌朝7時', 'scream_phone_orange_cat', '目覚ましが\n殺意の音', 'dance_trending_cat', 'ふつうに\n出社'),
        ('翌朝9時', 'despair_dramatic_kitten', '会議中\n記憶がない', 'eat_pop_cat', '朝マック\nセット'),
        ('昼12時', 'sad_black_dog', 'ポカリだけ\n3本目', 'excited_hodomoe_city_cat', 'ランチは\n家系ラーメン'),
        ('夕方5時', 'stare_standing_marmot', 'まだ\n胃が重い', 'rizz_cat_rizz', '今日も\n飲みに行く？'),
        ('翌日', 'sleep_sleeping_cat', '有給を\n使うか迷う', 'dance_three_kittens', '昨日の記憶で\nもう一杯'),
        ('2日後', 'sad_looking_away_tabby', 'やっと\n普通のごはん', 'calmdown_dancing_cat', 'なにそれ'),
        ('3日後', 'stand_real_sheep', '筋肉痛まで\n来る', 'shady_dancing_man', '次の飲み会\n予約'),
        ('1週間後', 'realize_wet_cat_stare', 'お酒\nやめます', 'dance_white_dog', '週3で\n忘年会'),
        ('本音', 'snore_snoring_dog', '飲み会は\n1次会まで\n(金ないねん)', 'dance_filmed_by_gray_cat', '12月は大体\n二日酔い'),
    ]
    return Wd.vs_rows(ST, rows, heads=('20代', '40代'))


if __name__ == "__main__":
    Wd.run(cuts(), Wd.rich_band([("{y}20代vs40代", 96, Wd.BLACK, 95), ("{y}二日酔いが治るまでの時間", 90, Wd.BLACK, 245)], 0, 330),
           os.path.join(Wd.HERE, "out", "short_165_futsukayoi_nendai.mp4"), os.path.join(Wd.HERE, "out", "short_165_futsukayoi_nendai_preview"))
