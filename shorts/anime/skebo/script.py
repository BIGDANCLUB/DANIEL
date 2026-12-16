"""アニメ設定3D 第9話「ターボエンジン付きスケボーの作り方」（名探偵コナン）の台本（59秒）。
言い切り（だ・である）。出だしは「◯◯でも ◯◯すれば それはもう ◯◯だ。だが〜」。逆接は5回ほど、「これが◯◯だ」は6〜7回。
板と車輪から始めて、モーター・トラック・ベアリング・電池・太陽電池パネル・ターボエンジン・ブレーキ・サスペンション・スイッチ・メーター・ライトと機能を足していき、
最後に、小学生が持っていても変にならないよう部品を板の中に隠して完成。
作中のスケボー（色や形）はまねない。人物は出さない（出しても足元や小さな後ろ姿）。声は VOICEVOX 青山龍星。"""

LINES = [
    dict(text="ただの板でも 車輪をつければ", scene="s01_board"),
    dict(text="それはもう スケボーだ", scene="s01_board"),
    dict(text="だが 足でけらないと 進まない", scene="s02_kick"),
    dict(text="そこで 後ろに 小さなモーターをつける", scene="s03_motor"),
    dict(text="これが モーターだ", scene="s03_motor", label="モーター"),
    dict(text="曲がれるように", scene="s03b_truck"),
    dict(text="車輪を かたむく軸で 支える", scene="s03b_truck"),
    dict(text="これが トラックだ", scene="s03b_truck", label="トラック"),
    dict(text="回りを なめらかにするため", scene="s03c_bearing"),
    dict(text="車輪の中に 小さな鉄の玉を入れる", scene="s03c_bearing"),
    dict(text="これが ベアリングだ", scene="s03c_bearing", label="ベアリング"),
    dict(text="次に 動かす力を ためるため", scene="s04_battery"),
    dict(text="板の中に 電池を入れる", scene="s04_battery"),
    dict(text="これが リチウムイオン電池だ", scene="s04_battery", label="リチウムイオン電池"),
    dict(text="しかし 電池は すぐに切れる", scene="s05_solar"),
    dict(text="そこで 表に 日の光で 電気をつくる板を張る", scene="s05_solar", kana="ソコデ'/オモテニ'/ヒノ'/ヒカリ'デ/デ'ンキオ/ツク'ル/イ'タオ/ハル'"),
    dict(text="これが 太陽電池パネルだ", scene="s05_solar", label="太陽電池パネル"),
    dict(text="さらに もっと速く 走るため", scene="s06_turbo"),
    dict(text="後ろに 空気を噴き出す エンジンをつける", scene="s06_turbo"),
    dict(text="これが ターボエンジンだ", scene="s06_turbo", label="ターボエンジン"),
    dict(text="ところが 速すぎて 止まれない", scene="s07_brake"),
    dict(text="そこで 後ろの車輪に ブレーキをつける", scene="s07_brake"),
    dict(text="これが ディスクブレーキだ", scene="s07_brake", label="ディスクブレーキ"),
    dict(text="でも でこぼこ道で 体が はねる", scene="s08_susp"),
    dict(text="そこで 車輪の上に ばねを入れる", scene="s08_susp"),
    dict(text="これが サスペンションだ", scene="s08_susp", label="サスペンション"),
    dict(text="足元で 速さを変えられるよう", scene="s09_switch"),
    dict(text="板に スイッチを うめこむ", scene="s09_switch"),
    dict(text="電池の残りが 分かるよう", scene="s09b_meter"),
    dict(text="小さな メーターをつける", scene="s09b_meter"),
    dict(text="夜道でも 走れるように", scene="s10_light"),
    dict(text="前に ライトをつける", scene="s10_light"),
    dict(text="だが 機械だらけの板を 持った小学生は", scene="s11_odd"),
    dict(text="どう見ても あやしい", scene="s11_odd"),
    dict(text="そこで 部品を全部 板の中に 隠す", scene="s12_hide"),
    dict(text="おめでとう", scene="s13_done"),
    dict(text="これで ターボエンジン付き スケボーの 完成だ", scene="s13_done", label="ターボエンジン付きスケボー"),
]

TOTAL = 59.0
LEAD = 0.2
TAIL = 1.2
GAP = 0.22
SPEAKER = 13         # 青山龍星 ノーマル
PITCH = 0.0
INTONATION = 1.2
