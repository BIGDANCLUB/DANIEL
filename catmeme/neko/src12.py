"""面白猫動画 素材12（12/20 ユーザー提供：歩いていて溝のふたに足を落とし、撮っている人に八つ当たりして去る猫・1本）。字幕はユーザー指定「うるさい！／見るな！」。"""
SRC = "src/src12.mp4"
CROP_H = 1024
CLIPS = [
    dict(name="miruna", t=(0.0, 6.35), cap=("うるさい！", "見るな！"),
         se=[(0.75, "game_dq_miss", -5), (1.6, "question_mark_pop_confused_huh", -6), (3.5, "whoosh_shu", -5), (4.05, "tsukkomi_bishi", -3),
             (5.0, "anime_shinchan_taraan", -8)]),
]
