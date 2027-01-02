"""ショート175：日本vs世界 社内イベント（world_short.py・段階でくらべる型・ネタ全振り）。約52秒。

python3 catmeme/short_175_shanai_event.py → out/short_175_shanai_event.mp4
- 12/14 ユーザー指定：ショート候補から 4（社内イベント 1か月前→当日）
- 右＝世界（赤）、左＝日本（青）。世界が先に言う＝いつもの順
- 札だけの時間は短く・札の音はカードをめくる音・全体は短め（12/7）
- 最後の段はスマホ猫と踊る猫・（失神）を使わない（12/12 ルール）。字幕は極端かつ具体的。だれもけなさない
"""
import os

import world_short as Wd

ST = 'bg25_office_desk'
TOTAL = 52.0


def cuts():
    # (札, 右＝世界の猫, 世界の字幕, 左＝日本の猫, 日本の字幕)
    rows = [
        ('1か月前', 'dance_happy_banana_cat', 'チームで\nBBQに決定', 'stare_big_eyes_tabby_kitten', '宴会芸の\nメンバー発表'),
        ('3週間前', 'snore_snoring_dog', '（特に\n何もしない）', 'dance_wop_cat', '定時後に\n宴会芸の練習'),
        ('1週間前', 'money_counting_orange_cat', '肉を\n10kg注文', 'sad_looking_away_tabby', '余興の衣装を\n自腹で購入'),
        ('前日', 'stare_aloha_gray_cat', '天気予報を\nチェック', 'read_book_orange_kitten', '乾杯の順番を\n最終確認'),
        ('当日・開始', 'eat_pop_cat', 'いきなり\n肉を焼く', 'stare_interviewer_cat', '社長の\nあいさつ20分'),
        ('30分後', 'dance_three_kittens', '家族も犬も\n参加', 'blank_black_cat_zoning_out', '来賓の\nあいさつ\nまだ続く'),
        ('1時間後', 'dance_edm_cat', 'ビール片手に\nダンス', 'meow_gray_white_kitten', 'やっと\n乾杯'),
        ('宴会芸', 'film_phone_orange_white_cats', 'みんなで\n写真', 'despair_dramatic_kitten', '順番が来る前に\n時間切れ'),
        ('翌日', 'happy_hamster_open_arms', '最高の\n1日だった！', 'stare_tabby_wide_eyes_cat', '「来年も\n同じメンバーで」'),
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
    Wd.run(cuts(), Wd.rich_band([("{y}日本vs世界", 96, Wd.BLACK, 95), ("{y}社内イベント", 96, Wd.BLACK, 245)], 0, 330),
           os.path.join(Wd.HERE, "out", "short_175_shanai_event.mp4"), os.path.join(Wd.HERE, "out", "short_175_shanai_event_preview"))
