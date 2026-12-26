"""面白猫動画 素材6（12/20 ユーザー提供：二本足で踊って池に落ちる猫・1本）。字幕はユーザー指定「お笑い芸人」。
※二本足で歩いて踊る動きで、左下に小さく「AI生成」らしい表示がある＝AI で作られた動画とみられる（12/20 ユーザー指定で画面の表示は切った。公開するときは概要欄や YouTube の設定で AI の動画だと伝える）"""
SRC = "src/src06.mov"
CROP_H = 975   # 12/20 ユーザー指定：左下の「AI生成」の表示が入らない高さで切る
CROP_TOP = 54   # 上の「リミックス」などのボタン（画面収録の写りこみ）を切る
CLIPS = [
    dict(name="owarai", t=(0.0, 14.9), cap=("", "お笑い芸人"),
         se=[(0.8, "boing_01", -8), (1.8, "whoosh_shu", -6), (2.55, "game_mario_jump_retro_hop_excited", -6), (2.85, "fall_hyuu", -8),
             (3.3, "explosion_baan", -10), (5.4, "question_mark_pop_confused_huh", -6), (8.0, "chin_bell_failure_sad_ending", -5),
             (12.0, "deflate_hyororo", -8)]),
]
