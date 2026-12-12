"""ショート172：日本vs世界 メールの長さ（world_short.py・段階でくらべる型・ネタ全振り）。約52秒。

python3 catmeme/short_172_mail_nagasa.py → out/short_172_mail_nagasa.mp4
- 12/12 ユーザー指定：GPT-6.3 Astra（Codex）に出してもらったショート候補20個から 5（メールの長さ）
  Astra の案：1行 OK！vs宛名／5行 要件終了vs新年の挨拶／オチ「全38行で伝えたいことは『了解』」
- 右＝世界（赤）、左＝日本（青）。札はメールの行数（1行目→38行目→送信）。世界が先に言う＝いつもの順
- 12/7 からの好み：札だけの時間は短く（1段目は札と猫が同時・ほかは0.35秒）・札の音はカードをめくる音・全体は短め
- 12/12 ユーザー指定：最後の日本のオチを変更（スマホ猫と踊る猫は使いすぎ）→「相手からの返信 また38行」・目を見開いて固まる猫
- 字幕は極端かつ具体的でウケ狙い。どの国・人もけなさない（※よくあるイメージ）
"""
import os

import world_short as Wd

ST = 'bg25_office_desk'
TOTAL = 52.0


def cuts():
    # (札, 右＝世界の猫, 世界の字幕, 左＝日本の猫, 日本の字幕)
    rows = [
        ('1行目', 'smug_squint_bicolor_cat', 'OK!', 'work_typing_cat', '株式会社△△\n営業部\n部長 様'),
        ('2行目', 'wave_waving_cat', '（送信済み）', 'stare_interviewer_cat', 'いつも大変\nお世話になって\nおります'),
        ('3行目', 'eat_pop_cat', 'ランチ中', 'talk_orange_white_sitting_cat', '株式会社□□の\n田中でございます'),
        ('5行目', 'punch_boxing_white_cat', 'ジムで\n筋トレ中', 'read_book_orange_kitten', '新年あけまして\nおめでとう\nございます'),
        ('10行目', 'snore_snoring_dog', 'ビーチで\n昼寝', 'think_chin_paw_orange_cat', '旧年中は格別の\nご高配を\n賜り…'),
        ('15行目', 'dance_three_kittens', '家族と\nディナー', 'stare_big_eyes_tabby_kitten', 'さて、\n標記の件に\nつきまして…'),
        ('25行目', 'sleep_sleeping_cat', 'もう寝た', 'despair_dramatic_kitten', '末筆ながら\n貴社の益々の\nご発展を…'),
        ('38行目', 'happy_hamster_open_arms', '返信が来た\n「Great!」', 'realize_wet_cat_stare', '本題：\n了解しました'),
        ('送信', 'laugh_laughing_dog', 'Have a\nnice day!', 'stare_tabby_wide_eyes_cat', '相手からの返信\nまた38行'),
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
    Wd.run(cuts(), Wd.rich_band([("{y}日本vs世界", 96, Wd.BLACK, 95), ("{y}メールの長さ", 90, Wd.BLACK, 245)], 0, 330),
           os.path.join(Wd.HERE, "out", "short_172_mail_nagasa.mp4"), os.path.join(Wd.HERE, "out", "short_172_mail_nagasa_preview"))
