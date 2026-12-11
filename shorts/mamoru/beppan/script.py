"""MM-005「もしも別班に尾行されたら」の台本（ドラマの話題をきっかけにした「もしも」の回。ドラマの絵・人物・音楽は使わない）。
3話 v10 の構成が型。声は四国めたん あまあま（話者0）。text の「/」は字幕の切れ目。"""

LINES = [
    dict(scene="s01_open", text="帰り道、/うしろの足音が/ずっと/同じ速さで/ついてくる"),
    dict(scene="s02_glass", text="お店のガラスに/映ったのは、/さっき駅にいた/黒いコートの男"),
    dict(scene="s02b_stop", text="わたしが止まると、/男も/止まった"),
    dict(scene="s03_case", text="もしも、/相手が/ドラマの/「別班」のような/プロだったら？", red=True),
    dict(scene="s04_after", text="プロの尾行は、/人をかえ、/距離をかえて、/気づかれないように/続く"),
    dict(scene="s04b_real", text="現実でも、/ストーカーの相談は/年に/約2万件。/他人ごとじゃない"),
    dict(scene="s05_rewind", text="", rewind=1.8),
    dict(scene="s06_check", text="ふり返るより、/お店のガラスや/カーブミラーで/うしろを見る"),
    dict(scene="s06b_phone", text="スマホを見るふりをして、/カメラで/うしろを映す"),
    dict(scene="s07_turn", text="角を/2回/曲がっても/ついてきたら、/尾行のうたがい"),
    dict(scene="s07b_cross", text="道を/わたって/反対側へ。/同じ動きなら/要注意"),
    dict(scene="s08_store", text="家には/帰らない。/コンビニや/明るいお店に/入る"),
    dict(scene="s08b_help", text="店員さんに/「つけられています」と/伝える"),
    dict(scene="s09_call", text="危ないと思ったら、/すぐ/110番"),
    dict(scene="s09b_buzzer", text="防犯ブザーは、/すぐ鳴らせる所に/つけておく"),
    dict(scene="s09c_line", text="家族に/電話を/つないだまま/歩く"),
    dict(scene="s10_taxi", text="帰りは/タクシーか、/家族に/迎えに来てもらう"),
    dict(scene="s11_record", text="つきまといが続くなら、/日時と場所を/メモして/警察に相談"),
    dict(scene="s12_face", text="相手が/プロでも、/守り方は同じ。/あなたなら"),
    dict(scene="s13_loop", text="うしろの人、/気づけますか？"),
]
READ = {"別班": "べっぱん", "110番": "ひゃくとおばん", "2万件": "にまんけん"}
REWIND_Q = "どうすれば尾行をまけるのか？"

SPEAKER = 0
SPEED = 1.22
PITCH = 0.0
INTONATION = 1.1
LEAD = 0.15
GAP = 0.24
PAUSE_AFTER_DEMO = 0.4
TAIL = 0.25
