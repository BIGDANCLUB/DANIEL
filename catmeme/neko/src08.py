"""面白猫動画 素材8（12/20 ユーザー提供：魚をくわえて走ってきて、ガラス戸を前足で連打する猫・1本）。字幕はユーザー指定「オラオラオラオラ」。"""
SRC = "src/src08.mov"
CROP_H = 1920
RUSH = [(round(1.55 + 0.14 * k, 2), "hit_dogo_maou", -6) for k in range(13)]   # オラオラ＝連打（1.55〜3.3秒）
CLIPS = [
    dict(name="oraora", t=(0.0, 6.8), cap=("", "オラオラオラオラ"),
         se=[(0.15, "dash_super_fast", -8)] + RUSH + [(3.55, "don_hit", -3), (4.4, "shine_kiraan_maou", -9)]),
]
