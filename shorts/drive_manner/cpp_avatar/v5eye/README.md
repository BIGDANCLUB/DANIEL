# v5 の目の高さの試し（2026-12-22）
v5 の写し。元の v5 は変えていない。cpp_avatar/ で実行する。
- A（目の高さだけ動画 m6_17 に）：`OUT=out/minase_v5_A.vrm EYE=0.9 v5eye/.tmp/minase --vrm`
- B（A＋頭と顔を8%横へ、あごを少し短く、目の開きを10%低く）：`OUT=out/minase_v5_B.vrm EYE=0.3 CHIN=5.0 WIDE=0.08 FLAT=0.90 v5eye/.tmp/minase --vrm`
- 画像：`node v5eye/render.cjs trial`、並べる：drive_manner/ で `python3 cpp_avatar/v5eye/sheet.py`
