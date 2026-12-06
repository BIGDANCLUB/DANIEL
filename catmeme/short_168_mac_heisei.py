"""ショート168：平成の自分に言っても信じないこと マック編（world_short.py・いつもの段階でくらべる型）。59.9秒。

python3 catmeme/short_168_mac_heisei.py → out/short_168_mac_heisei.mp4
- 12/6 ユーザー指定：これまでのショートの構図にする（参考どおりの形の版は short_168_mac_heisei_ref.py）
- 左＝現在（青）、右＝平成（赤）。どの段も「現在が言う → 平成が言い返す」の順（"J"＝左が先）
- 商品の写真は下のまん中（pic_mid・ユーザー提供：backgrounds/shorts_pic/168_mac）
- 値段（税込・標準店舗）：現在＝2026年2月25日の価格改定後（てりやき400円・ナゲット290円は公式サイト）。平成＝ハンバーガー59円（2002年）、
  チーズバーガー80円（2000〜02年の平日価格）、てりやき199円（2003年7月まで）、ナゲット5ピース199円（2005年2月まで）、
  ポテトS 150円（2013年）、ビッグマック280円（1995年）
- 最後の段は（失神）とスマホ猫と踊る猫（ルール）
"""
import os

import world_short as Wd

ST = 'mc02_seat'
P = os.path.join(Wd.HERE, "backgrounds", "shorts_pic", "168_mac")
Wd.I.BGS.append(os.path.join(Wd.HERE, "backgrounds", "jidaraku", "19_mac"))   # 背景：マックの店内（自堕落 #19 の写真）


def cuts():
    # (札, 右＝平成の猫, 平成の字幕, 左＝現在の猫, 現在の字幕, 写真)
    rows = [
        ('ハンバーガー', 'laugh_laughing_dog', 'どんな嘘だよ\n今59円だよ？', 'smug_squint_bicolor_cat', 'ハンバーガーが\n190円だぜ', 'p_hamburger'),
        ('チーズバーガー', 'mock_swinging_cat', '平日なら\n80円だろｗ', 'stare_lying_tabby_cat', 'チーズバーガーが\n240円だぜ', 'p_cheese'),
        ('てりやき', 'yell_orange_fat_cat', '倍じゃんｗ\n199円だろ', 'think_chin_paw_orange_cat', 'てりやきが\n400円だぜ', 'p_teriyaki'),
        ('ナゲット5ピース', 'rizz_cat_rizz', '冗談きつい\n199円だよ', 'stare_big_eyes_tabby_kitten', 'ナゲット5個で\n290円だぜ', 'p_nugget'),
        ('ポテトS', 'surprise_big_pupils_cat', '盛りすぎｗ\n150円だよ？', 'sad_looking_away_tabby', 'ポテトSが\n220円だぜ', 'p_potato'),
        ('ビッグマック', 'eat_pop_cat', 'ワンコインｗ\n280円だよ', 'huh_huh_cat', 'ビッグマックが\n500円だぜ', 'p_bigmac'),
        ('ビッグマックセット', 'dance_filmed_by_gray_cat', '定食屋\n行くわ\n（失神）', 'despair_dramatic_kitten', 'セットだと\n770円だぜ', 'p_bigmac_set'),
    ]
    cs = Wd.vs_rows(ST, [r[:5] + (None, None, "J") for r in rows], heads=('現在', '平成'))
    for k, r in enumerate(rows):
        for c in cs[3 * k: 3 * k + 3]:
            c["pic_mid"] = (os.path.join(P, r[5] + ".png"), 420)
        for c in cs[3 * k + 1: 3 * k + 3]:
            c["pic_cont"] = True
    return cs


if __name__ == "__main__":
    Wd.run(cuts(), Wd.rich_band([("{y}平成vs現在", 96, Wd.BLACK, 95), ("{y}信じられるか？（マック編）", 90, Wd.BLACK, 245)], 0, 330),   # 12/6 ユーザー指定：帯「平成vs現在／信じられるか？（マック編）」
           os.path.join(Wd.HERE, "out", "short_168_mac_heisei.mp4"), os.path.join(Wd.HERE, "out", "short_168_mac_heisei_preview"))
