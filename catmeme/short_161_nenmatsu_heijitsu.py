"""ショート161：土日休みvs平日休み　年末年始のリアル（world_short.py・段階でくらべる型・12/1 ユーザー指定：ベンチマーク人気の「リアルな感じ方」×時期もの）。59.9秒。

python3 catmeme/short_161_nenmatsu_heijitsu.py → out/short_161_nenmatsu_heijitsu.mp4
- 11/28 自分のチャンネル分析：伸びるのは「全員に自分の数字がある」×「札が時間・気温などの段階」
- 11/28 伸びた動画の字幕の書き方に合わせる＝短い言い切りと具体的な行動の対比、段階が進むほど極端、最後は札をひねって（失神）とスマホ猫と踊る猫
- 11/28 ユーザー指定：コメントを増やすため、字幕は極端かつ具体的でウケ狙い（iPhone18ProMAX のように）
- 右＝平日休み、左＝土日休み。札は年末年始の日付。※よくあるイメージです（仕事によって違います）
- Wd.vs_rows（少し前の形・左に移っても右の字幕は残す・右の字幕は赤）。どの地域・国・人もけなさない
"""
import os

import world_short as Wd

ST = 'bg54_station_crowd_map'


def cuts():
    # (札, 右の猫, 右の字幕, 左の猫, 左の字幕)
    rows = [
        ('12月28日', 'work_typing_cat', 'まだ普通に\n出勤', 'dance_trending_cat', '仕事納めで\n大掃除ごっこ'),
        ('12月29日', 'calmdown_dancing_cat', '電車ガラガラで\n快適すぎる', 'stare_tabby_wide_eyes_cat', '帰省ラッシュで\n新幹線デッキ'),
        ('12月30日', 'call_customer_service_cat', '人が少なくて\n仕事が回らない', 'snore_snoring_dog', '実家のこたつと\n一体化'),
        ('12月31日', 'blank_black_cat_zoning_out', '大晦日も\nシフト', 'eat_crunchy_cat_luna', '紅白見ながら\n年越しそば'),
        ('1月1日', 'money_counting_cream_cat', '元日出勤で\n手当がつく', 'spit_not_my_taste_cat', 'おせちに飽きて\nカップ麺'),
        ('1月2日', 'fight_cat_fight', '初売りの\nお客さんで\n戦場', 'happy_hamster_open_arms', '福袋に\n3万円溶かす'),
        ('1月3日', 'sad_looking_away_tabby', '休みの人のSNSを\nそっと閉じる', 'sulk_hungry_cat', '休み明けが\n怖くて眠れない'),
        ('1月4日', 'stare_lying_tabby_cat', 'やっと休み\n(誰も遊んで\nくれない)', 'weird_meowing_cat', '仕事始めで\n死んだ目'),
        ('本音', 'dance_filmed_by_gray_cat', '平日に休めば\nどこも空いてる', 'think_chin_paw_orange_cat', '1月の3連休まで\nあと何日？'),
    ]
    return Wd.vs_rows(ST, rows, heads=('土日休み', '平日休み'))


if __name__ == "__main__":
    Wd.run(cuts(), Wd.rich_band([("{y}土日休みvs平日休み", 96, Wd.BLACK, 95), ("{y}年末年始のリアル", 90, Wd.BLACK, 245)], 0, 330),
           os.path.join(Wd.HERE, "out", "short_161_nenmatsu_heijitsu.mp4"), os.path.join(Wd.HERE, "out", "short_161_nenmatsu_heijitsu_preview"))
