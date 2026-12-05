"""ショート167（12/5 作り直し：いつもの左右の構図・冒頭にいちばんの見せ場を激しいエフェクトで・約42秒にスピードアップ）：20代vs40代　筋肉痛が来るまでの日数（world_short.py・段階でくらべる型・12/3 ユーザー指定：既存型・ネタ全振り）。59.9秒。

python3 catmeme/short_167_kinnikutsu_nendai.py → out/short_167_kinnikutsu_nendai.mp4
- 11/28 自分のチャンネル分析：伸びるのは「全員に自分の数字がある」×「札が時間・気温などの段階」
- 11/28 伸びた動画の字幕の書き方に合わせる＝短い言い切りと具体的な行動の対比、段階が進むほど極端、最後は札をひねって（失神）とスマホ猫と踊る猫
- 11/28 ユーザー指定：コメントを増やすため、字幕は極端かつ具体的でウケ狙い（iPhone18ProMAX のように）
- 右＝40代、左＝20代。札は運動してからの日数。ネタ全振り。※よくあるイメージです（人によって違います）
- Wd.vs_rows（少し前の形・左に移っても右の字幕は残す・右の字幕は赤）。どの地域・国・人もけなさない
"""
import os

import world_short as Wd

ST = 'bg02_room'


def cuts():
    # (札, 右の猫, 右の字幕, 左の猫, 左の字幕)
    rows = [
        ('当日の夜', 'stare_lying_tabby_cat', 'まだ\n余裕で\n元気', 'dance_trending_cat', 'もう\n筋肉痛'),
        ('翌朝', 'smug_squint_bicolor_cat', '若いって\nいいね', 'despair_dramatic_kitten', '階段が\nこわい'),
        ('翌日の昼', 'huh_huh_cat', 'まだ来ない\n…ふふん', 'happy_hamster_open_arms', 'もう治った'),
        ('2日後', 'scream_standing_marmot', '来た', 'eat_pop_cat', '次はどこ\n鍛える？'),
        ('3日後', 'sad_black_dog', 'くしゃみで\n全身が痛い', 'dance_edm_cat', 'また運動\nしてきた'),
        ('5日後', 'confused_i_dont_know_cat', '何の筋肉痛か\n思い出せない', 'rizz_cat_rizz', '腹筋\n割れてきた'),
        ('1週間後', 'sad_banana_cat_cry', 'まだ\nロボット歩き', 'showoff_gojo_cosplay_cat', 'フルマラソン\n申し込んだ'),
        ('2週間後', 'stand_real_sheep', '治ったと思ったら\n寝違えた', 'dance_three_kittens', 'ジムの\n常連'),
        ('本音', 'dance_filmed_by_gray_cat', '筋肉痛って\n楽しい！', 'snore_snoring_dog', '運動は\n年1回まで'),
    ]
    cs = Wd.vs_rows(ST, rows, heads=('20代', '40代'), total=40.0)   # 12/5 ユーザー指定：全体のスピード感を上げる（59.9秒 → 約40秒）
    # 12/5 ユーザー指定：始まってすぐ、いちばんの見せ場（5日後「何の筋肉痛か思い出せない」）をエフェクト激しく
    hook = dict(cs[3 * 5 + 2])
    hook.update(dur=2.4, hype=True, free_len=True, se="explosion_chudoon")
    hook["cats"] = [dict(q) for q in hook["cats"]]
    return [hook] + cs


if __name__ == "__main__":
    Wd.run(cuts(), Wd.rich_band([("{y}20代vs40代", 96, Wd.BLACK, 95), ("{y}筋肉痛が来るまでの日数", 90, Wd.BLACK, 245)], 0, 330),
           os.path.join(Wd.HERE, "out", "short_167_kinnikutsu_nendai.mp4"), os.path.join(Wd.HERE, "out", "short_167_kinnikutsu_nendai_preview"))
