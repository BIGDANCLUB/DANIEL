"""ショート171：日本vs世界 正月太り（world_short.py・段階でくらべる型・ネタ全振り）。約52秒。

python3 catmeme/short_171_shogatsubutori.py → out/short_171_shogatsubutori.mp4
- 12/11 ユーザー指定：ショート候補20個から 6（正月太り 元日→1月7日）。「どちらも太らせろ」＝日本も世界も食べまくって太る
- 右＝世界（赤）、左＝日本（青）。札は元日の朝→1月7日→体重計。世界が先に言う＝いつもの順
- 12/7 からの好み：札だけの時間は短く（1段目は札と猫が同時・ほかは0.35秒）・札の音はカードをめくる音・全体は短め
- 字幕は極端かつ具体的でウケ狙い。最後の段は（失神）とスマホ猫と踊る猫。どの国・人もけなさない（※よくあるイメージ）
"""
import os

import world_short as Wd

ST = 'bg02_room'
TOTAL = 52.0


def cuts():
    # (札, 右＝世界の猫, 世界の字幕, 左＝日本の猫, 日本の字幕)
    rows = [
        ('元日の朝', 'dance_edm_cat', 'シャンパンで\n朝から乾杯', 'eat_crunchy_cat_luna', 'おせち3段\nひとりで完食'),
        ('元日の昼', 'yell_orange_fat_cat', 'ターキーの\n丸焼き1羽', 'eat_pop_cat', 'おもち\n8個'),
        ('元日の夜', 'happy_hamster_open_arms', 'チーズフォンデュ\nおかわり無限', 'meow_ragdoll_chubby_cat', 'すき焼きの\nシメにうどん3玉'),
        ('1月2日', 'eat_chips_cat', '残りのターキーで\nサンドイッチ10個', 'stare_lying_tabby_cat', 'おせちの残り\n＋カップ麺'),
        ('1月3日', 'dance_happy_banana_cat', 'ドーナツ\n1ダース', 'eat_chips_cat', '箱根駅伝を見ながら\nポテチ3袋'),
        ('1月4日', 'rizz_cat_rizz', 'ケーキの残りを\n朝ごはんに', 'work_typing_cat', '仕事始めのお菓子\n全部食べる'),
        ('1月6日', 'scream_standing_marmot', 'ズボンの\nボタンが飛ぶ', 'despair_dramatic_kitten', 'スーツの\nボタンが閉まらない'),
        ('1月7日', 'showoff_gojo_cosplay_cat', 'ジムに\n入会だけする', 'yell_orange_fat_cat', '七草がゆを\n3杯おかわり'),
        ('体重計', 'laugh_laughing_dog', '＋7kg\nNo problem!', 'dance_filmed_by_gray_cat', '＋8kg\n（失神）'),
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
    Wd.run(cuts(), Wd.rich_band([("{y}日本vs世界", 96, Wd.BLACK, 95), ("{y}正月太り", 96, Wd.BLACK, 245)], 0, 330),
           os.path.join(Wd.HERE, "out", "short_171_shogatsubutori.mp4"), os.path.join(Wd.HERE, "out", "short_171_shogatsubutori_preview"))
