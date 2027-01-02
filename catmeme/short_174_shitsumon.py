"""ショート174：日本vs世界 「質問ありますか？」（world_short.py・段階でくらべる型・ネタ全振り）。約52秒。

python3 catmeme/short_174_shitsumon.py → out/short_174_shitsumon.mp4
- 12/13 ユーザー指定：GPT-6.3 Astra（Codex）の候補から 13（質問ありますか？）
  Astra の案：開始直後 挙手10人vs0人／終了直前 0人／オチ「終了後、講師の周りに個別質問の行列23人」
- 右＝世界（赤）、左＝日本（青）。札は説明会の流れ（説明中→質問ありますか？→終了後）。世界が先に言う＝いつもの順
- 札だけの時間は短く・札の音はカードをめくる音・全体は短め（12/7）
- 最後の段はスマホ猫と踊る猫・（失神）を使わない（12/12 ルール）。字幕は極端かつ具体的。どの国・人もけなさない
"""
import os

import world_short as Wd

ST = 'bg75_seminar_hall'
TOTAL = 52.0


def cuts():
    # (札, 右＝世界の猫, 世界の字幕, 左＝日本の猫, 日本の字幕)
    rows = [
        ('説明中', 'punch_tabby_cat_reach', '話の途中で\n手を挙げる', 'read_book_orange_kitten', '全員\n無言でメモ'),
        ('「質問ありますか？」', 'dance_three_kittens', '挙手\n10人', 'blank_black_cat_zoning_out', '0人\n（全員下を向く）'),
        ('10秒後', 'talk_orange_white_sitting_cat', '質問というか\n自分の意見を5分', 'stare_standing_marmot', '沈黙\n空調の音だけ'),
        ('30秒後', 'rage_talking_cat', '質問者同士で\n議論が始まる', 'sad_looking_away_tabby', '司会と\n目を合わせない'),
        ('1分後', 'laugh_laughing_dog', '関係ない話で\n盛り上がる', 'confused_i_dont_know_cat', '司会「では\n私から1つ…」'),
        ('終了直前', 'call_customer_service_cat', '「あと3つ\nいい？」', 'stare_lying_tabby_cat', '「特にない\nようですので」'),
        ('終了', 'wave_waving_cat', 'Bye!\n（即帰る）', 'sleepy_sleepy_cat', '全員で拍手'),
        ('終了後', 'eat_pop_cat', 'もうランチ', 'walk_approaching_orange_cat', '講師の前に\n個別質問の\n行列23人'),
        ('翌日', 'snore_snoring_dog', '内容は\n忘れた', 'work_typing_cat', 'メールで質問\n（38行）'),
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
    Wd.run(cuts(), Wd.rich_band([("{y}日本vs世界", 96, Wd.BLACK, 95), ("{y}「質問ありますか？」", 90, Wd.BLACK, 245)], 0, 330),
           os.path.join(Wd.HERE, "out", "short_174_shitsumon.mp4"), os.path.join(Wd.HERE, "out", "short_174_shitsumon_preview"))
