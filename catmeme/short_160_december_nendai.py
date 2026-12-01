"""ショート160：20代vs40代　12月のリアルな感じ方（world_short.py・段階でくらべる型・12/1 ユーザー指定：ベンチマーク人気の「リアルな感じ方」×時期もの）。59.9秒。

python3 catmeme/short_160_december_nendai.py → out/short_160_december_nendai.mp4
- 11/28 自分のチャンネル分析：伸びるのは「全員に自分の数字がある」×「札が時間・気温などの段階」
- 11/28 伸びた動画の字幕の書き方に合わせる＝短い言い切りと具体的な行動の対比、段階が進むほど極端、最後は札をひねって（失神）とスマホ猫と踊る猫
- 11/28 ユーザー指定：コメントを増やすため、字幕は極端かつ具体的でウケ狙い（iPhone18ProMAX のように）
- 右＝40代、左＝20代。札は12月の日付。※よくあるイメージです（人によって違います）
- Wd.vs_rows（少し前の形・左に移っても右の字幕は残す・右の字幕は赤）。どの地域・国・人もけなさない
"""
import os

import world_short as Wd

ST = 'bg109_calendar'


def cuts():
    # (札, 右の猫, 右の字幕, 左の猫, 左の字幕)
    rows = [
        ('12月1日', 'stare_standing_marmot', 'もう1年終わる\n早すぎる', 'excited_hodomoe_city_cat', 'イルミネーション\n誰と行く？'),
        ('12月10日', 'money_counting_orange_cat', 'ボーナスは\n住宅ローンへ\n直行', 'showoff_gojo_cosplay_cat', 'iPhone\n即予約'),
        ('12月15日', 'sad_black_dog', '忘年会\n3連チャンで\n胃薬', 'dance_edm_cat', '忘年会は\n全部参加'),
        ('12月20日', 'despair_dramatic_kitten', '年賀状\nまだ1枚も\n書いてない', 'flip_emo_cat_hair', '年賀状？\nLINEでよくない？'),
        ('12月24日', 'scream_phone_orange_cat', '子どもの\nプレゼント\n売り切れ', 'rizz_cat_rizz', 'クリスマス\n予定ある風'),
        ('12月25日', 'confused_i_dont_know_cat', 'ケンタッキーの\n予約忘れた', 'eat_pop_cat', 'ひとりでケーキ\nホール食い'),
        ('12月28日', 'sad_banana_cat_cry', '大掃除で\n腰をやる', 'slack_nail_filing_cat', '大掃除？\n引っ越すまで\nしない'),
        ('12月31日', 'sleep_sleeping_cat', '紅白を見ながら\n22時に寝落ち', 'dance_three_kittens', 'カウントダウン\nライブで叫ぶ'),
        ('本音', 'stand_real_sheep', '来年こそ\n健康診断で\n引っかからない', 'dance_filmed_by_gray_cat', '来年こそ\n彼女つくる'),
    ]
    return Wd.vs_rows(ST, rows, heads=('20代', '40代'))


if __name__ == "__main__":
    Wd.run(cuts(), Wd.rich_band([("{y}20代vs40代", 96, Wd.BLACK, 95), ("{y}12月のリアルな感じ方", 90, Wd.BLACK, 245)], 0, 330),
           os.path.join(Wd.HERE, "out", "short_160_december_nendai.mp4"), os.path.join(Wd.HERE, "out", "short_160_december_nendai_preview"))
