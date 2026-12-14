"""アニメ設定3D 第7話「海賊船の作り方」（ONE PIECE）の台本（59秒）。
言い切り（だ・である）。出だしは「◯◯でも ◯◯すれば それはもう ◯◯だ。だが〜」。つなぎ言葉は だが・でも・しかし・ところが・とはいえ を混ぜる。
小舟から、一般的な帆船（海賊船）の作りを一つずつ足していき、最後にマストのてっぺんに海賊旗を揚げる。
作中の船（羊やライオンの船首像など）や、作中の海賊旗（麦わら帽子のどくろ）はまねない。旗は昔からある どくろと骨の一般的な海賊旗。
人物は出さない（出しても手や遠くの小さな人影）。言い回しは自分で書いたもの。声は VOICEVOX 青山龍星。"""

LINES = [
    dict(text="ただの小舟でも 帆を張れば", scene="s01_boat"),
    dict(text="それはもう 船だ", scene="s01_boat"),
    dict(text="だが 小舟では 大波で ひっくり返る", scene="s02_wave"),
    dict(text="そこで 船の底に 太い背骨を通す", scene="s03_keel"),
    dict(text="これが 竜骨だ", scene="s03_keel", label="竜骨"),
    dict(text="しかし 骨だけでは 水が入る", scene="s04_hull"),
    dict(text="そこで あばら骨に 板を張り", scene="s04_hull"),
    dict(text="すき間に タールを詰める", scene="s04_hull"),
    dict(text="ところが 大きな船は こいでも進まない", scene="s05_mast"),
    dict(text="そこで 太いマストを立てて 大きな帆を張る", scene="s05_mast"),
    dict(text="でも 風向きが変わると 進めない", scene="s06_yard"),
    dict(text="そこで 帆を横木とロープで 回せるようにする", scene="s06_yard"),
    dict(text="とはいえ これでは 曲がれない", scene="s07_rudder", kana="ト'ワイエ/コレデワ'/マガレナイ'"),
    dict(text="そこで 船の後ろに 舵をつける", scene="s07_rudder"),
    dict(text="だが 止まりたい時に 止まれない", scene="s08_anchor"),
    dict(text="そこで 重い錨を積む", scene="s08_anchor"),
    dict(text="しかし 甲板からでは 遠くが見えない", scene="s09_nest"),
    dict(text="そこで マストの上に 見張り台をつける", scene="s09_nest"),
    dict(text="ところが 長い航海で 食料が尽きる", scene="s10_hold"),
    dict(text="そこで 船の中に 樽を積む", scene="s10_hold"),
    dict(text="でも 敵の船に襲われたら 戦えない", scene="s11_cannon"),
    dict(text="そこで 船の横に 大砲を並べる", scene="s11_cannon"),
    dict(text="しかし 夜の海では 仲間の船と ぶつかる", scene="s11b_lamp"),
    dict(text="そこで 船尾に 大きなランタンを つるす", scene="s11b_lamp"),
    dict(text="とはいえ これでは ほかの船と 見分けがつかない", scene="s12_head", kana="ト'ワイエ/コレデワ'/ホカノ'/フ'ネト/ミワケガ'/ツカ'ナイ"),
    dict(text="そこで 船の先に 船首像をつける", scene="s12_head"),
    dict(text="おめでとう", scene="s13_done"),
    dict(text="これで 大海原を 渡れる船の完成だ", scene="s13_done"),
    dict(text="最後に マストのてっぺんに", scene="s14_flag"),
    dict(text="海賊旗を 揚げる", scene="s14_flag", label="海賊旗", kana="カイゾ'クキオ/アゲル'"),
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
