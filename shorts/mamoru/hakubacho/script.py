"""MM-001「駅のホームで後ろから押されたら」の台本（SCRIPT.md と同じ）。
text の「/」は字幕の切れ目（1〜2語ずつ）。red=True は赤い字幕。scene は場面名。"""

LINES = [
    dict(scene="s01_open", text="駅で/後ろに/並んでいるのは/ただの/乗客だ、/でも"),
    dict(scene="s02_push", text="11月30日の夜、/東京の/地下の駅で、/19歳の/大学生が、/後ろから/押された", red=True),
    dict(scene="s03_rewind", text="", rewind=3.0),
    dict(scene="s04_choose", text="押した男は、/ホームドアのない/駅を、/わざと/選んでいた"),
    dict(scene="s05_door", text="だから、/ホームドアの/ある駅では、/ドアの前で/待つ"),
    dict(scene="s06_twostep", text="ドアのない/駅では、/黄色い/ブロックから、/2歩/うしろで/待つ"),
    dict(scene="s07_stagger", text="2歩あれば、/押されても、/ホームの上で/とまれる。/でも"),
    dict(scene="s08_crowd", text="混んでいると、/うしろに/人が/立ってしまう"),
    dict(scene="s09_bench", text="そんな時は、/ベンチに/座って/待つ"),
    dict(scene="s10_wall", text="座れない時は、/壁ぎわに/立つ。/背中に/壁があれば、/うしろに/死角は/できない"),
    dict(scene="s11_fall", text="もし/落ちたら、/ホームの下の/すき間に/体を/入れる。/見ていた人は、/非常ボタンを/押す"),
    dict(scene="s12_face", text="2歩の距離と、/まわりを/見る目が/身を/守るのだ。/それでも"),
    dict(scene="s13_loop", text="ほとんどの/人は/まだ/こう/思っている"),
]

SPEAKER = 13          # 青山龍星 ノーマル
SPEED = 1.08
PITCH = -0.03         # 少し低く
INTONATION = 0.95     # 淡々と
LEAD = 0.15           # 最初の声までの間
GAP = 0.32            # 行と行の間
TAIL = 0.25
