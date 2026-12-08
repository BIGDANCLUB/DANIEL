# 第2話の動画化（MiniMax H3 / Colab）の手順

H3 は**あなたの PC 側**で動かします（このクラウドのセッションからは PC に直接届かないため）。
コマンドは Claude が実行します。あなたが PowerShell を打つ必要はありません。

## 0. PC と Claude をつなぐ（どちらか1つ）
- **A（おすすめ）**：PC の Claude デスクトップアプリで「設定 → Claude Code → Remote Control」を開き、フォルダ `C:\work\daniel\darwin` を追加する。
  → このセッションから PC のフォルダにつなげられるようになり、Claude がそのまま続きを実行します。
- **B**：PC の Claude デスクトップアプリで `C:\work\daniel\darwin` を開いた新しいセッションを作り、「`shorts/narou/ep01/h3/README.md` の手順で H3 を作って」と頼む。

## 1. 素材をそろえる（Claude が行う）
1. この `episode.json` を `episodes\narou_ep02\episode.json` に置く
2. 絵（Google ドライブの第2話フォルダ）から、episode.json の id の絵を `episodes\narou_ep02\images\` に同じ名前で置く
3. 絵は 1600x900 → H3 では 1344x768 にして使う

## 2. Colab を起動する（ここだけあなたの操作）
- `ugoira\COLAB_START.md` のとおり、Colab（A100・ハイメモリ）を起動し、モデルは MyDrive/h3_models。HIGH_VRAM を確認
- 表示された**トンネル URL を Claude に伝える**（Claude は `$env:UGOIRA_COMFY_URL` に入れて使う。URL はファイルやコミットには書かない）

## 3. 生成（Claude が行う）
1. `python tools/comfy_h3.py narou_ep02 --plan`（計画の確認）
2. `--only A01_kechar_laugh`（1本だけためして、動きと絵くずれを確認）
3. よければ全部（28本）。真っ黒になったら `--redo --seed` で2回まで作り直し
4. `--check` で全部そろったか確認

## 4. 終わったら
- **Colab は必ず「ランタイム > 接続解除して削除」**（つないだままだと課金が続きます）
- できた `episodes\narou_ep02\out\clips\*.mp4` を Google ドライブの第2話フォルダの中の `clips` フォルダに入れる
- クラウド側で `gdrive_pull.py` で取りこみ → `render.py` で動く絵入りの動画に書き出し直します（変わったカットだけ作り直すので早い）

## H3 のルール（episode.json に入っているもの）
- 1本12秒まで（最大277フレーム）・フレーム数は 17k+5・24fps
- LoRA lightx2v 4 step。chest / expressive / add_style は False。音楽はなし
- 絵の中の文字・紋章は崩れやすい（剣の刃や紋章は崩れやすいので動きを小さく）
