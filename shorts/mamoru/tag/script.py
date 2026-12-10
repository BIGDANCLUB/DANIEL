"""MM-004「紛失防止タグのストーカー」の台本。声は四国めたん あまあま（話者0）。3話 v10 の構成が型。
text の「/」は字幕の切れ目。red=True は赤い字幕。"""

LINES = [
    dict(scene="s01_open", text="スマホに/「持ち主の分からない/タグが/近くにあります」と/通知が出た"),
    dict(scene="s02_find", text="車を調べると、/バンパーの裏に/小さなタグが/かくれていた"),
    dict(scene="s03_case", text="11月、/静岡県で、/20代の女性の車に/タグを付けた男が/逮捕された", red=True),
    dict(scene="s03b_notice", text="女性は、/スマホの通知で/タグに気づいたという"),
    dict(scene="s04_after", text="男は/SNSで/「行動を/監視している」と/送っていた"),
    dict(scene="s04b_arrest", text="12月には/茨城県でも、/同じような事件で/男が逮捕されている"),
    dict(scene="s05_rewind", text="", rewind=1.8),
    dict(scene="s06_alert", text="「不明なタグ」の/通知は、/無視しない。/アンドロイドは/設定でオンにしておく"),
    dict(scene="s06b_scan", text="アンドロイドは/「今すぐスキャン」で、/近くのタグを/探せる"),
    dict(scene="s07_car", text="車は、/バンパーの裏、/ナンバーの裏、/座席の下を/見る"),
    dict(scene="s07b_bag", text="カバンの/ポケットや/底も/確かめる"),
    dict(scene="s08_photo", text="見つけても/捨てない。/写真を撮って、/証拠にする"),
    dict(scene="s08b_police", text="タグは/袋に入れて、/そのまま/交番へ"),
    dict(scene="s09_home", text="すぐに/家へ/帰らない。/人のいるお店か/交番へ"),
    dict(scene="s10_share", text="家族や/友だちに、/今いる場所を/伝えておく"),
    dict(scene="s11_police", text="「どこにいるか/知ってる」と/言われたら、/すぐ/警察に相談"),
    dict(scene="s12_face", text="その通知は、/あなたを守る/サイン。/あなたなら"),
    dict(scene="s13_loop", text="その通知、/無視しますか？"),
]
READ = {"SNS": "エスエヌエス"}
REWIND_Q = "どうすれば早く気づけたのか？"

SPEAKER = 0          # 四国めたん あまあま（固定）
SPEED = 1.22
PITCH = 0.0
INTONATION = 1.1
LEAD = 0.15
GAP = 0.24
PAUSE_AFTER_DEMO = 0.4
TAIL = 0.25
