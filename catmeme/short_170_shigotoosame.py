"""ショート170：日本vs世界 仕事納めの1日（world_short.py・段階でくらべる型・ネタ全振り）。約52秒。

python3 catmeme/short_170_shigotoosame.py → out/short_170_shigotoosame.mp4
- 12/9 ユーザー指定：ショート候補20個から 4（会社の仕事納め）
- 右＝世界（赤）、左＝日本（青）。札は仕事納めまでの時間（1週間前→当日→仕事始め）。世界が先に言う＝いつもの順
- 12/7 からの好み：札だけの時間は短く（1段目は札と猫が同時・ほかは0.35秒）・札の音はカードをめくる音（ピッは耳障り）・全体は短め
- 12/9 ユーザー修正：当日の朝 日本「もういない人の机もなぜか自分が掃除する」／当日の昼 日本「年始の挨拶スケジュール確認中」（猫も変更）／
  21時 世界「スーパーで酒と食料買い溜め」／仕事始め 日本「社長の年頭あいさつを拝聴」（放心する猫）
- 字幕は極端かつ具体的でウケ狙い。最後の段は（失神）とスマホ猫と踊る猫。どの国・人もけなさない（※よくあるイメージ）
"""
import os

import world_short as Wd

ST = 'bg25_office_desk'
TOTAL = 52.0


def cuts():
    # (札, 右＝世界の猫, 世界の字幕, 左＝日本の猫, 日本の字幕)
    rows = [
        ('1週間前', 'dance_happy_banana_cat', 'もう休み\n（12/20から）', 'work_typing_cat', '「年内に\n全部終わらせて」'),
        ('3日前', 'stare_aloha_gray_cat', 'ビーチで\n日焼け中', 'read_book_orange_kitten', '大掃除の\n担当表が\n回ってくる'),
        ('前日', 'snore_snoring_dog', '休み中は\n連絡不可', 'call_customer_service_cat', '年末のあいさつ\n電話30件'),
        ('当日の朝', 'sleep_sleeping_cat', '（まだ寝てる）', 'walk_white_duck', 'もういない人の\n机もなぜか自分が\n掃除する'),
        ('当日の昼', 'eat_pop_cat', '家族で\nごちそう', 'work_dog_staring_computer', '年始の挨拶\nスケジュール\n確認中'),
        ('当日15時', 'dance_edm_cat', 'スキー場で\nパーティー', 'scream_phone_orange_cat', '部長「来年の目標\n書いといて」'),
        ('定時', 'wave_waving_cat', 'Happy\nHolidays!', 'stare_standing_marmot', '誰も\n帰らない'),
        ('21時', 'dance_three_kittens', 'スーパーで\n酒と食料\n買い溜め', 'despair_dramatic_kitten', '1月4日の\n会議資料\n作ってる'),
        ('仕事始め', 'happy_hamster_open_arms', 'まだ\n2週間休み', 'blank_black_cat_zoning_out', '社長の年頭\nあいさつを\n拝聴'),
    ]
    cs = Wd.vs_rows(ST, rows, heads=('日本', '世界'))
    out = []
    for k in range(len(rows)):
        a, b, c = cs[3 * k: 3 * k + 3]
        if k > 0:
            if a.get("se") == ["pi"]:
                a["se"] = [{"f": "card_flip", "gain": -4}]
            out.append(dict(a, dur=0.35))
        out += [b, c]
    rest = [c for c in out if c["dur"] != 0.35]
    k = (TOTAL - 0.35 * (len(rows) - 1)) / sum(c["dur"] for c in rest)
    for c in rest:
        c["dur"] *= k
    out[0]["free_len"] = True
    return out


if __name__ == "__main__":
    Wd.run(cuts(), Wd.rich_band([("{y}日本vs世界", 96, Wd.BLACK, 95), ("{y}仕事納めの1日", 90, Wd.BLACK, 245)], 0, 330),
           os.path.join(Wd.HERE, "out", "short_170_shigotoosame.mp4"), os.path.join(Wd.HERE, "out", "short_170_shigotoosame_preview"))
