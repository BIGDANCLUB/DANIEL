# 第10話：絵63枚と動き63本を作り直す（Astra への依頼）

作業環境が新しくなり、第10話の絵（images/）と動き（clips/）の元データが消えました。公開した動画から、各場面のコマを取り出してあります。これをもとに、**同じ絵を、文字の枠なしで**作り直してください。

## 読むもの
- 見本のコマ：`_work/ep10_redo/ref/<ID>.jpg`（1920×1080、63枚。白い四角い枠か、白い吹き出しが1つ入っている。動画の圧縮で少しあれている）
- `shorts/rogo/ep10/images.py`・`prompts.md`・`images.json`（あなたが書いた絵のリスト、プロンプト、顔の位置）
- `shorts/rogo/ep10/astra_motion.py`・`ASTRA_MOTION_REPORT.md`・`ASTRA_ADD_REPORT.md`（あなたが作った動きのプログラム）、`cut_lengths.json`

## 1. 絵（63枚 → `shorts/rogo/ep10/images/<ID>.png`、1920×1080）
- 画像生成ツールに見本のコマを**参照画像として渡し**、「この絵と構図・人物・色・物の位置をまったく同じにして、白い文字の枠と吹き出しだけを消し、そこを自然な背景で埋める。圧縮のあれを消して、線をきれいにする」と頼む。
- **顔・髪・服・人の位置は見本から動かさない**（`images.json` の顔の位置をそのまま使うため）。ずれた場合は images.json の位置を直す。
- 絵の中に文字・ロゴを入れない。見本にない人や物を足さない。手や指がこわれていないこと。
- できたら見本と並べて1枚ずつ見くらべる。

## 2. 動き（63本 → `shorts/rogo/ep10/clips/<ID>.mp4`）
- 元の `astra_motion.py` を使って作る。絵が少し変わって合わない所（マスクや座標）は直す。長さは `cut_lengths.json` の longest_sec（最大30秒）。1920×1080、30fps、H.264、音なし。
- 手・持ち物・顔・列車の形をゆがめない。列車は本物らしい速さ。白黒のすじ、ふちのもやが無いか、コマを取り出して確かめる。

## してはいけないこと
- `script.txt` `config.json` `slides.json` `timeline.json` `voice_gemini/` と、ほかの回のフォルダを変えない。git の操作はしない。
- 同時に別の Astra が `_work/ep10_map/` と `shorts/rogo/ep10/map_route.py`・`clips/MAP*.mp4`・`images/MAP*.png` で地図を作っている。そちらにはさわらない。
- 作業ファイルは `_work/ep10_redo/` に置く。`ref/` は消さない。

## 終わったら
`shorts/rogo/ep10/ASTRA_REDO_REPORT.md` に、やさしい日本語で短く：作った数、見本と変わってしまった所、気になる所。
