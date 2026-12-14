"""アニメ設定3D 第6話「ミミックの作り方」（葬送のフリーレン）の台本（59秒）。
言い切り（だ・である）。出だしは「◯◯でも ◯◯すれば それはもう ◯◯だ。だが〜」。つなぎ言葉は だが・でも・しかし・ところが・とはいえ を混ぜる。
宝箱のふりをして冒険者を待ちぶせる魔物を、宝箱の側から一手ずつ作っていく。
作中の設定（宝箱に化けた魔物、見分ける魔法は99%当たる、それでも開けてしまう魔法使いがいる）をもとにする。
魔法使いはフードを深くかぶった紺のローブの汎用の人物（顔は見せない。白い髪・白い服・とがった耳は使わない）。
最後に、宝箱から下半身だけ出てジタバタする足と、吹き出し「まっくらー！ 出してー！」（作中のセリフはそのまま使わない）。言い回しは自分で書いたもの。声は VOICEVOX 青山龍星。"""

LINES = [
    dict(text="ただの宝箱でも 歯をつければ", scene="s01_teeth"),
    dict(text="それはもう 魔物だ", scene="s01_teeth"),
    dict(text="だが 歯がむき出しでは", scene="s02_scary"),
    dict(text="だれも 近づかない", scene="s02_scary"),
    dict(text="そこで 歯は ふたの内側に隠す", scene="s03_hide"),
    dict(text="これが ミミックだ", scene="s03_hide", label="ミミック"),
    dict(text="しかし 通路の真ん中に ぽつんとあると", scene="s04_alone"),
    dict(text="いかにも あやしい", scene="s04_alone"),
    dict(text="そこで 本物の宝箱と 同じ部屋に並ぶ", scene="s05_line"),
    dict(text="ところが 鍵のない箱は 疑われる", scene="s06_lock"),
    dict(text="そこで 鍵穴と 錠前をつける", scene="s06_lock"),
    dict(text="でも 呼吸が必要な魔物だと ふたが動いて ばれる", scene="s07_still"),
    dict(text="そこで 何年でも 息を止めて 待てる魔物にする", scene="s07_still"),
    dict(text="しかし 用心深い冒険者は 箱を蹴って 確かめる", scene="s08_kick"),
    dict(text="そこで 底を重くして びくとも動かない", scene="s08_kick"),
    dict(text="だが 剣で つつかれると 痛い", scene="s09_iron"),
    dict(text="そこで 角と ふちを 鉄で固める", scene="s09_iron"),
    dict(text="ところが 何が入っているか 分からない宝箱は", scene="s10_rumor"),
    dict(text="探しにくる人も いない", scene="s10_rumor"),
    dict(text="そこで 豪華な宝がある という噂を 近くの町に流す", scene="s10_rumor"),
    dict(text="でも 魔法使いは 金銀には 目もくれない", scene="s11_book"),
    dict(text="そこで すごい魔導書がある という噂も 流しておく", scene="s11_book"),
    dict(text="しかし 魔法使いには 見分ける魔法がある", scene="s12_magic"),
    dict(text="その魔法でも 当たるのは 99%だ", scene="s12_magic"),
    dict(text="そこで 残りの 1%に かける", scene="s13_bet"),
    dict(text="とはいえ 頭だけ かんでも 引きぬかれる", scene="s14_grab", kana="ト'ワイエ/アタマダケ'/カ'ンデモ/ヒキヌカレ'ル"),
    dict(text="そこで 中から 引きこむ 長い舌をつける", scene="s14_grab"),
    dict(text="おめでとう", scene="s15_done"),
    dict(text="これで 冒険者を 待ちぶせる 宝箱の完成だ", scene="s15_done"),
    dict(text="ただし", scene="s16_out"),
    dict(text="いちばん 引っかかるのは いちばん強い 魔法使いだ", scene="s16_out"),
]

TOTAL = 59.0
LEAD = 0.2
TAIL = 1.9         # 最後の一言のあと、宝箱から出た足がジタバタして吹き出しが出る間
GAP = 0.14
SPEAKER = 13         # 青山龍星 ノーマル
PITCH = 0.0
INTONATION = 1.2
