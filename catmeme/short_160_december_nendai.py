"""ショート160：20代vs40代　12月のリアルな感じ方（world_short.py・段階でくらべる型・12/1 ユーザー指定：ベンチマーク人気の「リアルな感じ方」×時期もの）。59.9秒。

python3 catmeme/short_160_december_nendai.py → out/short_160_december_nendai.mp4
- 11/28 自分のチャンネル分析：伸びるのは「全員に自分の数字がある」×「札が時間・気温などの段階」
- 11/28 伸びた動画の字幕の書き方に合わせる＝短い言い切りと具体的な行動の対比、段階が進むほど極端、最後は札をひねって（失神）とスマホ猫と踊る猫
- 11/28 ユーザー指定：コメントを増やすため、字幕は極端かつ具体的でウケ狙い（iPhone18ProMAX のように）
- 12/1 ユーザー修正：12/1 え、まだ今年半分くらいでは？・今年はクリボッチ絶対嫌だ／12/15 財布と胃腸の心配・全部参加(先輩の奢り)／12/20 年賀状ってなんだっけ（素材変更）／12/25 予約忘れてた・クリボッチ同士で飲み会／12/28 今年の成果を振り返る(何の成果も)（素材変更）／本音 40代 12月は光の速さで過ぎ去る
- 右＝40代、左＝20代。札は12月の日付。※よくあるイメージです（人によって違います）
- Wd.vs_rows（少し前の形・左に移っても右の字幕は残す・右の字幕は赤）。どの地域・国・人もけなさない
"""
import os

import world_short as Wd

ST = 'bg109_calendar'


def cuts():
    # (札, 右の猫, 右の字幕, 左の猫, 左の字幕)
    rows = [
        ('12月1日', 'stare_standing_marmot', 'え、まだ\n今年半分\nくらいでは？', 'excited_hodomoe_city_cat', '今年は\nクリボッチ\n絶対嫌だ'),
        ('12月10日', 'money_counting_orange_cat', 'ボーナスは\n住宅ローンへ\n直行', 'showoff_gojo_cosplay_cat', 'iPhone\n即予約'),
        ('12月15日', 'sad_black_dog', '忘年会で\n財布と胃腸の\n心配', 'dance_edm_cat', '忘年会は\n全部参加\n(先輩の奢り)'),
        ('12月20日', 'despair_dramatic_kitten', '年賀状\nまだ1枚も\n書いてない', 'huh_huh_cat', '年賀状って\nなんだっけ'),
        ('12月24日', 'scream_phone_orange_cat', '子どもの\nプレゼント\n売り切れ', 'rizz_cat_rizz', 'クリスマス\n予定ある風'),
        ('12月25日', 'confused_i_dont_know_cat', 'ケンタッキー\n予約忘れてた', 'eat_pop_cat', 'クリボッチ\n同士で\n飲み会'),
        ('12月28日', 'sad_banana_cat_cry', '大掃除で\n腰をやる', 'realize_wet_cat_stare', '今年の成果を\n振り返る\n(何の成果も)'),
        ('12月31日', 'sleep_sleeping_cat', '紅白を見ながら\n22時に寝落ち', 'dance_three_kittens', 'カウントダウン\nライブで叫ぶ'),
        ('本音', 'stand_real_sheep', '12月は\n光の速さで\n過ぎ去る', 'dance_filmed_by_gray_cat', '来年こそ\n彼女つくる'),
    ]
    return Wd.vs_rows(ST, rows, heads=('20代', '40代'))


if __name__ == "__main__":
    Wd.run(cuts(), Wd.rich_band([("{y}20代vs40代", 96, Wd.BLACK, 95), ("{y}12月のリアルな感じ方", 90, Wd.BLACK, 245)], 0, 330),
           os.path.join(Wd.HERE, "out", "short_160_december_nendai.mp4"), os.path.join(Wd.HERE, "out", "short_160_december_nendai_preview"))
