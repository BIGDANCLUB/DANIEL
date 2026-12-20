"""面白猫動画 素材1（12/20 ユーザー提供：export_1797668481840.mov・9本）。字幕は指定がなかったのでこちらで付けた。
12/21 ユーザー指定で字幕を変更（いい子だ＾＾／詰み／タイタニック／ダンガンロンパでこんなのあったな／挟み撃ち）"""
SRC = "src/src01.mov"
CROP_H = 960   # 下の白いテロップの帯（960〜1023行）を切る
# 12/20 ユーザー指定：ジャンプの音を毎回マリオにしない（ジャンプ音・バネ・ボヨンなどを混ぜる）
J, JB, JR = "game_mario_jump", "game_mario_jump_bao", "game_mario_jump_retro_hop_excited"
CLIPS = [
    dict(name="aircon", t=(0.0, 4.5), cap=("", "詰み"),
         se=[(0.30, "jump_low", -5), (0.85, "hit_dogo_maou", -4), (3.60, "fall_hyuu", -6), (4.10, "don_hit", -3)]),
    dict(name="toilet", t=(5.05, 10.45), cap=("窓から飛びおりたら", "着地点がトイレ"),
         se=[(5.05, "spring_byoin", -6), (5.85, "anime_shinchan_genkotsu", -5), (9.45, "dash_super_fast", -6)]),
    dict(name="negaeri", t=(11.0, 16.25), cap=("もっとデカいの", "買え！"),   # 12/21 ユーザー指定
         se=[(13.45, "fall_hyuu", -6), (14.45, "don_hit", -3), (15.3, "question_mark_pop_confused_huh", -6)]),
    dict(name="mado", t=(16.8, 24.5), cap=("派手に落ちたのに", "何事もなかった顔"),
         se=[(17.85, J, -6), (18.55, "fall_hyuu", -6), (19.35, "don_hit", -3), (22.2, "question_mark_pop_confused_huh", -6)]),
    dict(name="mattress", t=(25.05, 31.38), cap=("", "タイタニック"),
         se=[(25.7, "hit_dogo_maou", -5), (28.25, "fall_hyuu", -6), (29.6, "doon_heavy", -4)]),
    dict(name="yane", t=(31.95, 34.15), cap=("届くと思った", "届かなかった"),
         se=[(32.85, JR, -6), (33.25, "punch", -5), (33.45, "fall_hyuu", -8)]),
    dict(name="saku", t=(34.7, 40.3), cap=("", "ダンガンロンパでこんなのあったな"),
         se=[(35.9, "jump_landing", -4), (36.4, "jump_landing", -4), (36.9, "jump_landing", -4), (38.1, "anime_shinchan_genkotsu", -5),
             (38.7, "doon_heavy", -4)]),
    dict(name="kabe", t=(40.85, 44.65), cap=("狙いを定めて…", "壁"),
         se=[(43.55, "boing_02", -2), (43.85, "punch", -4), (44.2, "boing_fail", -8)]),
    dict(name="suisou", t=(45.2, 50.9), cap=("魚を見に行ったら", "自分が魚になった"),
         se=[(45.45, JB, 2), (46.45, "game_rockman_death_tiun_fail_game_over", -8), (48.5, "dash_super_fast", -6)]),
]
