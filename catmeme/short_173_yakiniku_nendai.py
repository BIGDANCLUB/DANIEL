"""ショート173：20代vs40代 焼肉の頼み方（world_short.py・段階でくらべる型・ネタ全振り）。約52秒。

python3 catmeme/short_173_yakiniku_nendai.py → out/short_173_yakiniku_nendai.mp4
- 12/13 ユーザー指定：ショート候補から「20代vs40代 焼肉の頼み方」
- 右＝40代（赤）、左＝20代（青）。札は焼肉の流れ（乾杯→1皿目→シメ→翌朝）。40代が先に言う＝いつもの順
- 12/13 ユーザー修正：2皿目 40代「ハラミを1皿だけ」／ライス 40代「小ライスでお腹いっぱい」20代「大ライスおかわり！ｗ」／
  中盤 40代「キムチとナムルがうめぇんだ」20代「豚ホルモンと牛ホルモンと鳥ホルモン！ｗ」／追加注文 20代「カルビ5皿じゃ足りなかった」／
  シメ 20代の猫を狂い笑う犬に／デザート 40代「ゆずソルベ美味すぎる（with胃腸薬）」20代「ゆずソルベ美味すぎる（with余り肉）」
- 札だけの時間は短く・札の音はカードをめくる音・全体は短め（12/7）
- 最後の段はスマホ猫と踊る猫・（失神）を使わない（12/12 ルール）。字幕は極端かつ具体的。どの年代もけなさない
"""
import os

import world_short as Wd

ST = 'j05_grill'
Wd.I.BGS.append(os.path.join(Wd.HERE, "backgrounds", "jidaraku", "01_yakiniku"))   # 背景：焼肉の網（自堕落 #1 の絵）
TOTAL = 52.0


def cuts():
    # (札, 右＝40代の猫, 40代の字幕, 左＝20代の猫, 20代の字幕)
    rows = [
        ('乾杯', 'smug_squint_bicolor_cat', 'ウーロン茶で\n（明日も仕事）', 'dance_edm_cat', '生ビール\nメガジョッキ'),
        ('1皿目', 'flip_emo_cat_hair', 'タン塩\nレモンで', 'eat_pop_cat', 'カルビ\n5人前'),
        ('2皿目', 'think_chin_paw_orange_cat', 'ハラミを\n1皿だけ', 'yell_orange_fat_cat', '上カルビ\n追加で5人前'),
        ('ライス', 'stare_lying_tabby_cat', '小ライスで\nお腹いっぱい', 'eat_crunchy_cat_luna', '大ライス\nおかわり！ｗ'),
        ('中盤', 'talk_orange_white_sitting_cat', 'キムチとナムルが\nうめぇんだ', 'happy_hamster_open_arms', '豚ホルモンと\n牛ホルモンと\n鳥ホルモン！ｗ'),
        ('追加注文', 'rizz_cat_rizz', 'サンチュ\nおかわり', 'dance_three_kittens', 'カルビ5皿じゃ\n足りなかった'),
        ('シメ', 'realize_wet_cat_stare', 'わかめスープで\n胃を整える', 'laugh_laughing_dog', '冷麺と\nビビンバ両方'),
        ('デザート', 'sleepy_sleepy_cat', 'ゆずソルベ\n美味すぎる\n（with胃腸薬）', 'sleepy_sleepy_cat', 'ゆずソルベ\n美味すぎる\n（with余り肉）'),
        ('翌朝', 'sad_black_dog', '胃もたれで\n朝ごはん抜き', 'punch_boxing_white_cat', '朝から\nカツ丼'),
    ]
    cs = Wd.vs_rows(ST, rows, heads=('20代', '40代'))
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
    Wd.run(cuts(), Wd.rich_band([("{y}20代vs40代", 96, Wd.BLACK, 95), ("{y}焼肉の頼み方", 90, Wd.BLACK, 245)], 0, 330),
           os.path.join(Wd.HERE, "out", "short_173_yakiniku_nendai.mp4"), os.path.join(Wd.HERE, "out", "short_173_yakiniku_nendai_preview"))
