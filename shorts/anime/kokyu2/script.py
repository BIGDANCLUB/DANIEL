"""アニメ設定3D 第3話「後宮の作り方」作り直し版の台本（59秒）。
「困ったこと → 対策 → でも また困る → 次の対策」を くり返す形。
  屋敷 → だれでも入れる → 壁と堀 → 力仕事が要る → 男の働き手 → お妃さまと結ばれるおそれ → 宦官 → 宦官にも見はり → まとめ役
  → 人がふえて もめる → 火事 → 水がめ → 位（四夫人） → 会う順番 → 名前の札 → 位を争って毒 → 毒見役 → 毒を知らないと見のがす → 薬屋の娘
  → 命がけ → 銀の食器 → 完成 → ただし 中の人も外に出られない（頭へループ）
人物は自作の汎用キャラクター（薬にくわしい毒見役の娘、宦官のまとめ役の美しい役人）。原作のキャラクターの見た目はまねない。
言い回しは自分で書いたもの。声は VOICEVOX 青山龍星。"""

LINES = [
    # 1) 屋敷 → だれでも入れる → 壁と堀
    dict(text="皇帝の お妃さまたちが", scene="s01_house", kana="コオテエノ'/オキサキサマタチガ'"),
    dict(text="暮らす 屋敷を作ります", scene="s01_house"),
    dict(text="でも これでは", scene="s02_intruder"),
    dict(text="だれでも 入れてしまいます", scene="s02_intruder"),
    dict(text="そこで 高い壁と 堀で囲みます", scene="s03_wall"),
    dict(text="門は ひとつだけです", scene="s03_wall"),
    # 2) 力仕事 → 男の働き手
    dict(text="でも 水くみや 荷運びは", scene="s04_labor"),
    dict(text="女の人だけでは 大変です", scene="s04_labor"),
    dict(text="そこで 男の働き手を 入れます", scene="s05_men"),
    # 3) 結ばれるおそれ → 宦官 → 宦官にも見はり → まとめ役
    dict(text="でも お妃さまと 結ばれたら", scene="s06_affair", kana="デ'モ/オキサキサマト'/ムスバレタ'ラ"),
    dict(text="だれの子か 分からなくなります", scene="s06_affair"),
    dict(text="そこで 子を作れない 男の役人", scene="s07_eunuch"),
    dict(text="宦官だけを 入れます", scene="s07_eunuch", label="宦官"),
    # 3b) 宦官にも見はり → まとめ役
    dict(text="でも 宦官にも 見はりが要ります", scene="s08_chief"),
    dict(text="そこで まとめ役を 置きます", scene="s08_chief"),
    dict(text="気づけば 3000人の町です", scene="s09_town", over="3000人"),
    # 3c) 火事 → 水がめ
    dict(text="でも 木の町は 火事がこわい", scene="s09b_fire"),
    dict(text="そこで 大きな水がめを 並べます", scene="s09b_fire"),
    dict(text="これが 門海です", scene="s09b_fire", label="門海", kana="コレガ'/モンカイデ'ス"),
    # 4) もめる → 位
    dict(text="でも 人がふえると もめます", scene="s10_rank"),
    dict(text="そこで 位をつけます", scene="s10_rank", kana="ソコデ'/クライオ'/ツケマ'ス"),
    dict(text="上の4人が 四夫人です", scene="s10_rank", label="四夫人", kana="ウエノ'/ヨ'ニンガ/シフジンデ'ス"),
    # 4b) 会う順番 → 名前の札
    dict(text="でも 皇帝に会う 順番を 取りあいます", scene="s10b_lot"),
    dict(text="そこで 名前の木の札を 取ります", scene="s10b_lot", kana="ソコデ'/ナマエノ'/キ'ノ/フダオ'/トリマ'ス"),
    dict(text="これが 緑頭牌です", scene="s10b_lot", label="緑頭牌", kana="コレガ'/リョクトオハイデ'ス"),
    # 5) 位を争って毒 → 毒見役
    dict(text="でも 位を争って", scene="s11_poison", kana="デ'モ/クライオ'/アラソ'ッテ"),
    dict(text="料理に 毒を入れる人が出ます", scene="s11_poison"),
    dict(text="そこで 先に食べて確かめる", scene="s12_taster"),
    dict(text="毒見役を置きます", scene="s12_taster", label="毒見役", kana="ドクミ'ヤクオ/オキマ'ス"),
    # 6) 毒を知らないと見のがす → 薬屋の娘
    dict(text="でも 毒を知らないと 気づけません", scene="s13_miss"),
    dict(text="そこで 薬にくわしい 薬屋の娘に", scene="s14_apothecary"),
    dict(text="その役を まかせます", scene="s14_apothecary"),
    # 6b) 命がけ → 銀の食器
    dict(text="でも 毒見役は 命がけです", scene="s15_silver", kana="デ'モ/ドクミ'ヤクワ/イノチガケデ'ス"),
    dict(text="そこで 食器を 銀にします", scene="s15_silver"),
    dict(text="毒にふれると 黒くなるからです", scene="s15_silver"),
    # 7) 完成 → 出られない
    dict(text="おめでとうございます", scene="s16_done"),
    dict(text="守りの かたい後宮の完成です", scene="s16_done", kana="マモリノ'/カタイ'/コオキュウノ'/カンセエデ'ス"),
    dict(text="ただし", scene="s17_out"),
    dict(text="中の人も 外に出られません", scene="s17_out"),
]

TOTAL = 59.0
LEAD = 0.2
TAIL = 0.6
GAP = 0.22
SPEAKER = 13         # 青山龍星 ノーマル
PITCH = 0.0
INTONATION = 1.2
