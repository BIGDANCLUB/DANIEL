"""ショート169：平成vs現在 信じられるか？（デート編）（world_short.py・いつもの段階でくらべる型）。約50秒。

python3 catmeme/short_169_date_heisei.py → out/short_169_date_heisei.mp4
- 12/7 ユーザー指定：平成vs現在の候補20個から 17（デート編）。作りは 168（マック編）と同じ
- 左＝平成（青）、右＝現在（赤）。どの段も「現在が言う → 平成が言い返す」の順
- 札だけの時間は短く（1段目は札と猫が同時・ほかは0.35秒）・札の音はカードをめくる音（12/7 ユーザー指定：ピッは耳障り）
- 12/7 ユーザー修正：出会い 平成「合コンで「王様だ～れだ！」」／写真 現在の猫を変更・平成「プリクラデコれる～☆」／デート代 現在「簡単に1万円飛ぶ」平成「カラオケプリクラ」／プレゼントの段を追加・全体を短く
- 字幕は極端かつ具体的でウケ狙い。最後の段は（失神）とスマホ猫と踊る猫。だれもけなさない
"""
import os

import world_short as Wd

ST = 'bg59_sakura_park'


def cuts():
    # (札, 右＝現在の猫, 現在の字幕, 左＝平成の猫, 平成の字幕)
    rows = [
        ('出会い', 'smug_squint_bicolor_cat', 'マッチング\nアプリで\n出会ったぜ', 'huh_huh_cat', '合コンで\n「王様だ～れだ！」'),
        ('待ち合わせ', 'stare_interviewer_cat', '位置情報\n共有してるぜ', 'confused_i_dont_know_cat', '駅の伝言板に\n書いとけよ'),
        ('連絡', 'sad_looking_away_tabby', '既読無視で\n終わったぜ', 'scream_phone_orange_cat', '家の電話で\n親父が出る'),
        ('写真', 'film_phone_orange_white_cats', 'インスタ用に\n100枚撮るぜ', 'laugh_laughing_dog', 'プリクラ\nデコれる～✨'),
        ('告白', 'rizz_cat_rizz', 'LINEで\n告白したぜ', 'surprise_big_pupils_cat', '放課後の\n校舎裏だろ'),
        ('プレゼント', 'work_typing_cat', 'ネットで\nポチって配送', 'stare_big_eyes_tabby_kitten', '手編みの\nマフラー'),
        ('お会計', 'money_counting_orange_cat', '割り勘で\nアプリ送金', 'stare_tabby_wide_eyes_cat', '男が全部\n払う時代'),
        ('おうちデート', 'sleepy_sleepy_cat', 'サブスクで\n映画見放題', 'despair_dramatic_kitten', 'レンタルビデオ\n延滞金3000円'),
        ('別れ', 'blank_black_cat_zoning_out', 'インスタ\nブロックで終了', 'sad_banana_cat_cry', '貸したMD\n返してくれ'),
        ('デート代', 'call_customer_service_cat', '簡単に\n1万円飛ぶ', 'dance_filmed_by_gray_cat', 'カラオケ\nプリクラ'),
    ]
    cs = Wd.vs_rows(ST, rows, heads=('平成', '現在'))
    TOTAL = 50.0   # 12/7 ユーザー指定：全シーンもう少し短く（1シーン追加して 59.9 → 50秒）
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
    Wd.run(cuts(), Wd.rich_band([("{y}平成vs現在", 96, Wd.BLACK, 95), ("{y}信じられるか？（デート編）", 90, Wd.BLACK, 245)], 0, 330),
           os.path.join(Wd.HERE, "out", "short_169_date_heisei.mp4"), os.path.join(Wd.HERE, "out", "short_169_date_heisei_preview"))
