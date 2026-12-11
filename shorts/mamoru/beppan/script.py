"""MM-005「もしも別班に尾行されたら」の台本（ドラマの話題をきっかけにした「もしも」の回。ドラマの絵・人物・音楽は使わない）。
3話 v10 の構成が型。声は四国めたん あまあま（話者0）。text の「/」は字幕の切れ目。"""

LINES = [
    dict(scene="s01_open", text="帰り道、/うしろの足音が/ずっと/同じ速さで/ついてくる"),
    dict(scene="s02_glass", text="お店のガラスに/映ったのは、/さっき駅にいた/黒いコートの男"),
    dict(scene="s02b_stop", text="わたしが止まると、/男も/止まった"),
    dict(scene="s03_case", text="もしも、/相手が/ドラマの/「別班」のような/尾行の達人だったら？", red=True),
    dict(scene="s04_after", text="達人は、/3人で交代し、/距離も服も変えて、/気づかれずに/ついてくる"),
    dict(scene="s04b_real", text="ふつうに走って逃げても、/すぐに/見つかってしまう"),
    dict(scene="s05_rewind", text="", rewind=1.8),
    dict(scene="s06_check", text="まずは確認。/ふり返らずに、/お店のガラスや/ミラーで見る"),
    dict(scene="s06b_route", text="プロも使う/「確認ルート」。/わざと遠回りして、/同じ顔が何度も出るかを見る"),
    dict(scene="s07_turn", text="角を2回曲がって、/人の少ない一本道へ。/ついてくる人は/かくれられない"),
    dict(scene="s08_store", text="出口が/2つ以上ある、/大きなお店や/駅ビルに入る"),
    dict(scene="s08b_coat", text="中で/髪をまとめて、/帽子をかぶり、/見た目を変える"),
    dict(scene="s08c_exit", text="入った所とは/ちがう出口から、/すばやく出る"),
    dict(scene="s09_call", text="それでも危ないと/思ったら、/すぐ/110番"),
    dict(scene="s10_taxi", text="家は/知られちゃダメ。/タクシーか、/家族の迎えで帰る"),
    dict(scene="s11_record", text="つきまといが続くなら、/日時と場所を/メモして/警察に相談"),
    dict(scene="s12_face", text="相手が/達人でも、/逃げ道はある。/あなたなら"),
    dict(scene="s13_loop", text="うしろの人、/気づけますか？"),
]
READ = {"別班": "べっぱん", "110番": "ひゃくとおばん"}
REWIND_Q = "どうすれば達人から逃げ切れるのか？"

SPEAKER = 0
SPEED = 1.22
PITCH = 0.0
INTONATION = 1.1
LEAD = 0.15
GAP = 0.24
PAUSE_AFTER_DEMO = 0.4
TAIL = 0.25
