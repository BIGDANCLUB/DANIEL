"""面白猫動画 素材4（12/20 ユーザー提供：机のふちにしがみついて落ち、何事もなかった顔で歩く猫・1本）。字幕はユーザー指定「最初から／落ちるつもりだったし」。"""
SRC = "src/src04.mp4"
CROP_H = 1024   # 下の白い帯はないので全部使う
CLIPS = [
    dict(name="ochiru_tsumori", t=(1.5, 11.6), cap=("最初から", "落ちるつもりだったし"),
         se=[(2.2, "jump_landing", -8), (3.3, "jump_landing", -8), (4.3, "jump_landing", -8), (4.85, "fall_hyuu", -8), (5.2, "don_hit", -3),
             (8.1, "shine_kiraan_maou", -8)]),
]
