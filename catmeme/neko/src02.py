"""面白猫動画 素材2（12/20 ユーザー提供：テレビの鳥に飛びつく猫・1本）。字幕はユーザー指定「本物でも／届いてない」。"""
SRC = "src/src02.mp4"
CROP_H = 1024   # 下の白い帯はないので全部使う
CLIPS = [
    dict(name="tv_tori", t=(1.0, 7.05), cap=("本物でも", "届いてない"),
         se=[(4.05, "game_mario_jump", -6), (4.48, "punch", -4), (4.75, "fall_hyuu", -8), (5.2, "don_hit", -3), (5.8, "anime_shinchan_taraan", -5)]),
]
