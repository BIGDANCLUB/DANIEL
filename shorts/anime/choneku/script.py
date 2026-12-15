"""アニメ設定3D 第8話「蝶ネクタイ型変声機の作り方」（名探偵コナン）の台本（59秒）。
言い切り（だ・である）。出だしは「◯◯でも ◯◯すれば それはもう ◯◯だ。だが〜」。逆接は5回ほど、「これが◯◯だ」は6〜7回。
マイクとスピーカーから始めて、変声の部品・ダイヤル・メモリー・アンプ・電池・ハウリングを打ち消す回路・指向性マイク・基板・スイッチと機能を足していき、
最後に、小学生が付けていても変にならないよう蝶ネクタイの中に収めて完成。
作中の蝶ネクタイ（赤い色やダイヤルの形）はまねない。人物は出さない（出しても手や小さな後ろ姿）。声は VOICEVOX 青山龍星。"""

LINES = [
    dict(text="ただのマイクでも スピーカーにつなげば", scene="s01_mic"),
    dict(text="それはもう 拡声器だ", scene="s01_mic"),
    dict(text="だが これでは 自分の声のままだ", scene="s02_same"),
    dict(text="そこで 声の高さを 変える部品を足す", scene="s03_chip"),
    dict(text="これが 変声チップだ", scene="s03_chip", label="変声チップ", kana="コレガ'/ヘンセイチ'ップダ"),
    dict(text="次に だれの声にするか 選べるように", scene="s04_dial"),
    dict(text="小さな ダイヤルをつける", scene="s04_dial", kana="チ'イサナ/ダ'イヤルオ/ツケ'ル"),
    dict(text="これが 周波数ダイヤルだ", scene="s04_dial", label="周波数ダイヤル"),
    dict(text="さらに 相手の声を まねられるよう", scene="s04b_memory"),
    dict(text="声を覚えておく 部品をつける", scene="s04b_memory"),
    dict(text="これが メモリーだ", scene="s04b_memory", label="メモリー"),
    dict(text="しかし 声が小さくて 遠くまで届かない", scene="s05_amp"),
    dict(text="そこで 声を大きくする 部品を入れる", scene="s05_amp"),
    dict(text="これが アンプだ", scene="s05_amp", label="アンプ"),
    dict(text="持ち歩くために", scene="s06_battery"),
    dict(text="電源は 小さな電池にする", scene="s06_battery"),
    dict(text="これが ボタン電池だ", scene="s06_battery", label="ボタン電池"),
    dict(text="スピーカーの音を マイクが拾うと キーンと鳴る", scene="s06b_howl"),
    dict(text="そこで その音を 打ち消す 回路を入れる", scene="s06b_howl"),
    dict(text="これが ハウリング防止回路だ", scene="s06b_howl", label="ハウリング防止回路"),
    dict(text="ところが まわりの雑音まで 拾ってしまう", scene="s07_noise"),
    dict(text="そこで 口元の音だけ 拾うマイクにする", scene="s08_direct"),
    dict(text="これが 指向性マイクだ", scene="s08_direct", label="指向性マイク"),
    dict(text="でも 部品がばらばらでは 持ち歩けない", scene="s09_board"),
    dict(text="そこで 全部を 小さな板にまとめる", scene="s09_board"),
    dict(text="これが 基板だ", scene="s09_board", label="基板"),
    dict(text="使わない時に 電池が減らないよう", scene="s10_switch"),
    dict(text="裏に 小さなスイッチをつける", scene="s10_switch"),
    dict(text="だが 機械を 首に下げた小学生は", scene="s11_odd"),
    dict(text="どう見ても あやしい", scene="s11_odd"),
    dict(text="そこで 全部を 蝶ネクタイの中に しまう", scene="s12_tie"),
    dict(text="おめでとう", scene="s13_done"),
    dict(text="これで 蝶ネクタイ型 変声機の 完成だ", scene="s13_done", label="蝶ネクタイ型変声機", kana="コレデ'/チョオネクタイガ'タ/ヘンセ'イキノ/カンセエダ'"),
]

TOTAL = 59.0
LEAD = 0.2
TAIL = 1.2
GAP = 0.22
SPEAKER = 13         # 青山龍星 ノーマル
PITCH = 0.0
INTONATION = 1.2
