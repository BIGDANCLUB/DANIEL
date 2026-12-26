"""面白猫動画 素材7（12/20 ユーザー提供：窓ガラスに飛びついて貼りつき、ずり落ちる猫・1本）。字幕はユーザー指定「貼り付いただけだし」。
※左下に小さく「AI-generated」の表示がある＝AI で作られた動画（12/20 ユーザー指定で画面の表示は切った。公開するときは概要欄や YouTube の設定で AI の動画だと伝える）"""
SRC = "src/src07.mov"
CROP_H = 1005   # 12/20 ユーザー指定：左下の「AI-generated」の表示が入らない高さで切る
CLIPS = [
    dict(name="haritsuki", t=(0.5, 7.0), cap=("", "貼り付いただけだし"),
         se=[(1.3, "game_mario_jump", -6), (1.5, "punch", -4), (1.8, "deflate_hyororo", -8), (2.4, "don_hit", -3),
             (3.4, "chin_bell_failure_sad_ending", -5)]),
]
