"""面白猫動画 素材15（12/20 ユーザー提供：茶トラが引き戸を開けておなかを見せ、入ってきた猫に頭をぽんぽんされる・1本）。字幕はユーザー指定「お利口さんは／嫌いじゃないぞ」。"""
SRC = "src/src15.mov"
CROP_H = 1024
CLIPS = [
    dict(name="orikousan", t=(0.0, 10.05), cap=("お利口さんは", "嫌いじゃないぞ"),
         se=[(3.8, "whoosh_shu", -5), (4.3, "don_hit", -4), (6.8, "sit_cute_chokon", -4), (7.4, "sit_cute_chokon", -4),
             (8.5, "anime_shinchan_taraan", -8), (9.6, "shine_kira_01", -8)]),
]
