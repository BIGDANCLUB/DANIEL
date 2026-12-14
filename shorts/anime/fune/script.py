"""アニメ設定3D 第7話「海賊船の作り方」（ONE PIECE）の台本（59秒）。
言い切り（だ・である）。出だしは「◯◯でも ◯◯すれば それはもう ◯◯だ。だが〜」。逆接（だが・しかし・でも・ところが）は4回ほどにおさえ、ほかは「次に」「〜ために」でつなぐ。部品ごとに「これが◯◯だ」で名前を出す。
小舟から、一般的な帆船（海賊船）の作りを一つずつ足していき、最後にマストのてっぺんに海賊旗を揚げる。
作中の船（羊やライオンの船首像など）や、作中の海賊旗（麦わら帽子のどくろ）はまねない。旗は昔からある どくろと骨の一般的な海賊旗。
人物は出さない（出しても手や遠くの小さな人影）。言い回しは自分で書いたもの。声は VOICEVOX 青山龍星。"""

LINES = [
    dict(text="ただの小舟でも 帆を張れば", scene="s01_boat"),
    dict(text="それはもう 船だ", scene="s01_boat"),
    dict(text="だが 小舟では 大波で ひっくり返る", scene="s02_wave"),
    dict(text="そこで 船の底に 太い背骨を通す", scene="s03_keel"),
    dict(text="これが 竜骨だ", scene="s03_keel", label="竜骨"),
    dict(text="次に あばら骨を 組む", scene="s04_hull"),
    dict(text="これが 肋材だ", scene="s04_hull", label="肋材", kana="コレガ'/ロクザイダ'"),
    dict(text="外側に 板を張り", scene="s04_hull"),
    dict(text="すき間に タールを詰める", scene="s04_hull"),
    dict(text="大きな船は こいでも 進まない", scene="s05_mast"),
    dict(text="そこで 太いマストを立てて 大きな帆を張る", scene="s05_mast"),
    dict(text="風向きが 変わっても 進めるように", scene="s06_yard"),
    dict(text="帆を 横木とロープで 回す", scene="s06_yard"),
    dict(text="これが 帆桁だ", scene="s06_yard", label="帆桁", kana="コレガ'/ホゲタダ'"),
    dict(text="曲がるためには", scene="s07_rudder"),
    dict(text="船の後ろに 舵をつける", scene="s07_rudder"),
    dict(text="止まる時は", scene="s08_anchor"),
    dict(text="重い錨を 海に下ろす", scene="s08_anchor"),
    dict(text="しかし 甲板からでは 遠くが見えない", scene="s09_nest"),
    dict(text="そこで マストの上に 見張り台をつける", scene="s09_nest"),
    dict(text="これが クロウズネストだ", scene="s09_nest", label="クロウズネスト"),
    dict(text="長い航海に そなえて", scene="s10_hold"),
    dict(text="船底の倉庫に 樽を積む", scene="s10_hold"),
    dict(text="これが 船倉だ", scene="s10_hold", label="船倉"),
    dict(text="でも 敵に襲われたら 戦えない", scene="s11_cannon"),
    dict(text="そこで 船の横に 窓をあけ 大砲を並べる", scene="s11_cannon"),
    dict(text="これが 砲門だ", scene="s11_cannon", label="砲門"),
    dict(text="夜の海で ぶつからないように", scene="s11b_lamp"),
    dict(text="船尾に ランタンを つるす", scene="s11b_lamp"),
    dict(text="ところが これでは どの船も 同じに見える", scene="s12_head"),
    dict(text="そこで 船の先に 像をつける", scene="s12_head"),
    dict(text="これが 船首像だ", scene="s12_head", label="船首像"),
    dict(text="おめでとう", scene="s13_done"),
    dict(text="これで 大海原を 渡れる船の完成だ", scene="s13_done"),
    dict(text="最後に マストのてっぺんに", scene="s14_flag"),
    dict(text="海賊旗を 揚げる", scene="s14_flag", kana="カイゾ'クキオ/アゲル'"),
    dict(text="これが ジョリー・ロジャーだ", scene="s14_flag", label="ジョリー・ロジャー", kana="コレガ'/ジョリイ'/ロ'ジャアダ"),
    dict(text="ただし", scene="s15_out"),
    dict(text="旗を揚げたとたん 海軍に 追われる", scene="s15_out"),
]

TOTAL = 59.0
LEAD = 0.2
TAIL = 1.5
GAP = 0.22
SPEAKER = 13         # 青山龍星 ノーマル
PITCH = 0.0
INTONATION = 1.2
