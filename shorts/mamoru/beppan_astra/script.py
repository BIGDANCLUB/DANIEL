"""水無瀬ショート第5話。/ は字幕の切れ目。"""
LINES = [
    dict(scene="station", text="東京、/駅前の商店街。/さっきから、/黒い帽子の人が/ついてくる"),
    dict(scene="passby", text="あれ？/私を/追い越してった"),
    dict(scene="relief", text="なんだ、/気のせいか"),
    dict(scene="relay", text="相手は別班。/尾行にかけては、/かなりの達人だ"),
    dict(scene="second", text="追い越す瞬間に/交代してた。/もう一人、/私の後ろにいる"),
    dict(scene="home", text="このままじゃ、/家がバレる！"),
    dict(scene="rewind", text="", rewind=1),
    dict(scene="glass", text="本屋のガラスに、/後ろの人が/映ってる。/黄色いバッグ？"),
    dict(scene="match", text="駅の改札でも、/今ここでも、/同じ人だ"),
    dict(scene="point", text="場所が変わっても/同じ人がいるか。/プロも見る/ポイントだ"),
    dict(scene="door", text="偶然かも。/でも、/確かめに戻らず、/人のいる本屋へ"),
    dict(scene="counter", text="店員さんに、/「つけられてます。/助けてください」"),
    dict(scene="shelter", text="尾行をまくコツは、/相手の視界から/外れること。/店員さんと/奥のレジへ"),
    dict(scene="call", text="危険を感じたら、/すぐ110番"),
    dict(scene="detail", text="「男の人に/つけられてます。/青葉駅、/東口の/星野書店です」"),
    dict(scene="wait", text="表で/待ってるかも。/姿が見えなくても/一人で出ない"),
    dict(scene="exit", text="警察が来てから、/一緒に/別の出口へ"),
    dict(scene="safe", text="家を知られずに、/逃げ切れた"),
    dict(scene="advice", text="怖いと思ったら、/確信がなくても/助けを呼んでね"),
    dict(scene="close", text="ところで、/黄色いバッグ、/最初から/気づいてた？"),
]
REWIND_Q = "どうすれば達人から逃げ切れる？"
READ = {"表で": "おもてで", "同じ人": "おなじひと", "別班": "べっぱん", "110番": "ひゃくとおばん", "青葉駅": "あおばえき", "星野書店": "ほしのしょてん"}
SPEAKER = 0
SPEED = 1.22
PITCH = 0.0
INTONATION = 1.1
LEAD = 0.08
GAP = 0.24
TAIL = 0.30
