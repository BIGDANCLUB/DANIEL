"""アニメ設定3D 第3話「後宮の作り方」（薬屋のひとりごと）の台本（59秒）。
第1話・第2話と同じ「困ったこと → だからこう作る → これが○○です」の型。最後は「ただし 外に出られません」で落とし、頭へループ。
作中の設定（アニメ公式サイトのキーワード）：後宮は四方を城壁と堀で囲まれ、門は二重。妃と女官で二千人、宦官を足すと三千人。
上級妃は宮を丸ごと、中級妃は棟、下級妃は部屋。上級妃の4人が四夫人。毒見役と銀の食器。
キャラクターは出さない（人物は汎用の人形）。言い回しは自分で書いたもの。声は VOICEVOX 青山龍星。"""

LINES = [
    # 1) 屋敷 → 壁と堀と二重の門
    dict(text="皇帝の お妃さまたちが", scene="s01_house", kana="コオテエノ'/オキサキサマタチガ'"),
    dict(text="暮らす 屋敷を作ります", scene="s01_house"),
    dict(text="でも これでは", scene="s02_intruder"),
    dict(text="だれでも 入れてしまいます", scene="s02_intruder"),
    dict(text="どろぼうも 入りたい放題です", scene="s02_intruder"),
    dict(text="そこで 四方を 高い壁で囲み", scene="s03_wall"),
    dict(text="まわりに 堀をほります", scene="s03_wall", kana="マワリニ'/ホ'リオ/ホリマ'ス"),
    dict(text="門は 二重にして", scene="s04_gate"),
    dict(text="橋は 必要なときだけ 下ろします", scene="s04_gate"),
    dict(text="橋を上げれば だれも入れません", scene="s04_gate"),
    # 2) 中で働く人 → 宦官、三千人の町
    dict(text="中に入れる男は", scene="s05_inside"),
    dict(text="皇帝と その身内だけ", scene="s05_inside"),
    dict(text="ほかの男は 入れません", scene="s05_inside"),
    dict(text="力仕事は 宦官という役人がします", scene="s06_work", kana="チカラシ'ゴトワ/カンガントイウ'/ヤクニンガ'/シマ'ス"),
    dict(text="お妃さまと 女官で2000人", scene="s07_town", over="2000人", kana="オキサキサマト'/ニョ'カンデ/ニセンニ'ン"),
    dict(text="宦官を足すと 3000人", scene="s07_town", over="3000人", kana="カンガンオ'/タ'スト/サンゼンニ'ン"),
    dict(text="もう 小さな町です", scene="s07_town"),
    # 3) 住まいの差 → 位
    dict(text="お妃さまにも 位があります", scene="s08_rank", kana="オキサキサマニモ'/クライガ'/アリマ'ス"),
    dict(text="下の位は 部屋ひとつ", scene="s08_rank", kana="シタノ'/クライワ'/ヘヤ'/ヒト'ツ"),
    dict(text="中の位は 建物ひとつ", scene="s08_rank"),
    dict(text="上の位は 宮殿をまるごと", scene="s09_palace"),
    dict(text="上の4人が 四夫人です", scene="s09_palace", label="四夫人", kana="ウエノ'/ヨ'ニンガ/シフジンデ'ス"),
    # 4) 毒 → 毒見役と銀の食器
    dict(text="ところが 争いが起きると", scene="s10_poison"),
    dict(text="料理に 毒を入れられます", scene="s10_poison"),
    dict(text="犯人は 中にいる かもしれません", scene="s10_poison"),
    dict(text="そこで 先に食べて確かめる", scene="s11_taster"),
    dict(text="毒見役を置きます", scene="s11_taster", label="毒見役", kana="ドクミ'ヤクオ/オキマ'ス"),
    dict(text="食器は 銀にします", scene="s12_silver"),
    dict(text="ある毒にふれると 黒くなるからです", scene="s12_silver"),
    dict(text="銀は 毒の見はり役です", scene="s12_silver"),
    # 5) 完成 → 出られない
    dict(text="おめでとうございます", scene="s13_done"),
    dict(text="守りの かたい後宮の完成です", scene="s13_done", kana="マモリノ'/カタイ'/コオキュウノ'/カンセエデ'ス"),
    dict(text="ただし", scene="s14_out"),
    dict(text="中の人も 外に出られません", scene="s14_out"),
]

TOTAL = 59.0
LEAD = 0.2
TAIL = 0.6
GAP = 0.22
SPEAKER = 13         # 青山龍星 ノーマル
PITCH = 0.0
INTONATION = 1.2
