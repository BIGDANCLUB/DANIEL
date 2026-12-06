# 第1話（冬の酒蔵）の動画化（MiniMax H3 / Colab）の手順

H3 は**あなたの PC 側**で動かします（このクラウドのセッションからは PC に直接届かないため）。
コマンドは Claude が実行します。あなたが PowerShell を打つ必要はありません。

## いまの状態（2026-12-06）
- 絵：Google ドライブ（フォルダ「１」）から 188 枚を取りこみずみ
- **足りない絵：冒頭の 13 枚（A01〜A13）**。H3 で動かす 8 本がここに入っているので、ドライブに追加してください
  （人物の基準の絵 CHAR_* は動画には使わないので、なくても大丈夫）
- 声：Gemini の1日の上限に達したため、まだ。上限が空いたら `story.py ep01` → `h3/make_episode.py` で秒数を確定する
- この `episode.json` の秒数は台本の字数からの**見込み**（全体の見込み 約22分）

## 0. PC と Claude をつなぐ（どちらか1つ）
- **A（おすすめ）**：PC の Claude デスクトップアプリで「設定 → Claude Code → Remote Control」を開き、フォルダ `C:\work\daniel\darwin` を追加する。
  → このセッションから PC のフォルダにつなげられるようになり、Claude がそのまま続きを実行します。
- **B**：PC の Claude デスクトップアプリで `C:\work\daniel\darwin` を開いた新しいセッションを作り、「`shorts/newch/ep01/h3/README.md` の手順で H3 を作って」と頼む。

## 1. 素材をそろえる（Claude が行う）
1. この `episode.json` を `episodes\newch_ep01\episode.json` に置く
2. 絵（Google ドライブの第1話フォルダ「１」）から、次の **20枚** を `episodes\newch_ep01\images\` に同じ名前で置く
   - 冒頭（8枚・まだドライブにない）：A01_kura_dawn_snow / A02_koshiki_steam / A04_shigeru_in_steam / A06_first_drop / A07_mai_offers_cup / A08_shigeru_sip / A11_kasujiru_steam / A13_kura_night_snow
   - 本編（9枚）：B10_stove_fire / D02_train_window_snow / D03_snow_station / D14_kasujiru_close / G02_rice_washing / G08_kura_steam_full / G22_bath_window_snow / I03_footbath / J12_cooling_pipe
   - 最後（3枚）：L11_wave_snow / N12_shigeru_window_spring / O01_endcard
3. 絵は 1672x941 → H3 では 1344x768 にして使う

## 2. Colab を起動する（ここだけあなたの操作）
- `ugoira\COLAB_START.md` のとおり、Colab（A100・ハイメモリ）を起動し、モデルは MyDrive/h3_models。HIGH_VRAM を確認
- 表示された**トンネル URL を Claude に伝える**（Claude は `$env:UGOIRA_COMFY_URL` に入れて使う。URL はファイルやコミットには書かない）

## 3. 生成（Claude が行う）
1. `python tools/comfy_h3.py newch_ep01 --plan`（計画の確認）
2. `--only A02_koshiki_steam`（1本だけためして、動きと絵くずれを確認）
3. よければ全部（20本・合計約150秒）。真っ黒になったら `--redo --seed` で2回まで作り直し
4. `--check` で全部そろったか確認

## 4. 終わったら
- **Colab は必ず「ランタイム > 接続解除して削除」**（つないだままだと課金が続きます）
- できた `episodes\newch_ep01\out\clips\*.mp4` を Google ドライブの第1話フォルダ「１」に入れる
- クラウド側で `gdrive_pull.py ep01 <フォルダ「１」の URL>` で取りこみ（mp4 は `ep01/clips/` に入る）
  → `render.py ep01` で書き出し（動画の場面は動画で、場面より短いときは最後のコマをゆっくり寄せて続ける）

## H3 の割りふり（参考動画4本の分析 `../../ref/MOTION_SUMMARY.md` にそろえた）
- 最初の約1分：8本（湯気・雪・新酒・杯を差し出す・飲む）。A06〜A08 は後半の「初しぼり」でも同じ動画を使う
- 本編：9本（ストーブの火・電車の窓・雪・粕汁・米洗い・蔵の湯気・足湯・冷却の水）
- 最後：3本（手をふる・春の窓辺・終わり画面の案内役）

## H3 のルール（episode.json に入っているもの）
- 1本12秒まで（最大277フレーム）・フレーム数は 17k+5・24fps
- LoRA lightx2v 4 step。chest / expressive / add_style は False。音楽はなし
- 小さな動きには「Movement starts immediately in the first frame.」を足してある
- 絵の中の文字・ラベルは崩れやすい（動きは小さめにしてある）
