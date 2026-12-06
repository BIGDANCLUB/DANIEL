# 新チャンネル（MiniMax H3 も使う漫画動画）引き継ぎメモ

老後シリーズ（`shorts/rogo/`、チャンネル「シニアの学習日記」）とは**別のチャンネル**。
ここでは参考動画の構成・作り方を**完全にまねる**。MiniMax H3（絵を少し動かす動画化）も使う。

## ユーザーについて（大事）
- 返事は**やさしい日本語**で。専門用語はさける。
- 視聴者：日本の50代以上の男性。
- 完成動画は `shorts/release/` に置き `git add -f` → コミット → プッシュ（変更のたびに）。
  リンクの形：`https://github.com/BIGDANCLUB/DANIEL/raw/<ブランチ>/shorts/release/<ファイル>.mp4`
  GitHub は1ファイル100MBまで → 公開用は約87MBに圧縮。高画質版（400MiB以下）は SendUserFile で送る。
- **GEMINI_API_KEY は「あるか・長さ」だけ確認し、値は絶対に表示しない。**
  Gemini は分析と声（TTS）に使ってよいと許可ずみ。
- 参考を探すときは Instagram より X を優先。
- 書き出しは場面ごと・止まっても続きから（render.py のしくみ）。

## 参考動画（これをまねる）
- https://www.youtube.com/watch?v=X4USmJgTowo
- 【漫画】60代のリゾートバイト、年末年始は温泉ホテルに住み込み…独身65歳「これで給料が出るのか」
- チャンネル「老後のお金ストーリー」、20分44秒、約114万回再生
- 分析：`ref/X4USmJgTowo_analysis.md`（Gemini で動画を見て分析したもの）
- 概要欄：`ref/X4USmJgTowo_description.txt`、サムネ：`ref/X4USmJgTowo_thumb.jpg`
- 要点
  - 主人公の**一人称**の語り（約280〜300字/分）、声は5人ほど
  - 絵は約180〜220枚（1枚4〜7秒）、85%はパッと切り替え、場面が変わる所だけ溶けるように切り替え
  - 絵はいつもゆっくり寄る・動く（ケン・バーンズ）
  - 湯気・雪・水・ストーブの火などの「部分的な動き」が**最初の1分に集中**、後半もところどころ
    → ここを MiniMax H3 で作る
  - 語りの箱は右上・縦書き明朝、吹き出しも縦書き、下の字幕はなし
  - 情報は小道具やセリフで見せる。最後に「1か月の答え合わせ」。終わり画面（顔アイコン）約9秒
  - サムネ：左右「前→後」比べ＋矢印、ラベル（例：毎月−3万円 / 月＋27万円）、吹き出し
- 参考（老後シリーズで一度検討し、やめたもの）：`ref/IwJXpfey_4A_*`（絵の切り替え・動画の使い方の分析）

## 使えるしくみ（`shorts/rogo/` にある。コピーして使ってよい）
- `story.py epXX` 台本 → 声（Gemini TTS）と時間割。`--sample N` で最初の N 章だけ
  - 台本の書き方：`= 章`、`@画像ID`、`N: 文/改行 | 読み`、`人物: 文 {読み方の指示}`、`~秒`、`#SLIDE1/2`
- `gemini_voice.py` 同じ声の文をまとめて読ませ、無音で切り分ける（1日の上限節約。12行ずつ）
  - TTS モデル gemini-3.8-flash-tts、確認は gemini-3.8-flash。1日の上限（429 per_day）に注意
- `render.py epXX` 書き出し。`config.json` の `pan`/`pan_scale`/`zoom_amount`/`clips`
  - `clips: true` で `clips/<画像ID>.mp4`（`_b` など続き番号も）を絵の代わりに使う ← MiniMax の動画をここに置く
  - 動きの順番 `MOTIONS=["zin","left","up","zout","right","down"]`
- `thumb.py epXX` サムネ（`thumb.json`）。今は老後シリーズの型 → 参考動画の「前→後」型に作り直す
- `gdrive_pull.py epXX <共有フォルダURL>` Google ドライブ（リンクを知っている全員）から絵は images/、mp4 は clips/ へ
- `audition.py` 声の聞きくらべ
- BGM：howlingindicator.net（老後シリーズでは heartwarming1.mp3 / piano_free.mp3）
- 注意：`story.py` などは `HERE` と `../bgm`、`../tts_gemini.py` を前提にしている。
  `shorts/newch/` に移すときは参照先を直すこと。
- H3 用の下書き：`shorts/rogo/h3/`（episode.json の形の例。老後シリーズでは使わないと決定）

## MiniMax H3 の作り方（ユーザーの指示そのまま）
**このクラウドのセッションからはユーザーの PC に届かない。** H3 の生成はユーザーの PC 側で動かす必要がある
（PC で動くセッション、または Remote Control で PC のフォルダをつなぐ）。クラウド側は
「どの絵を・何秒・どんな動きの英語プロンプトで」の計画（episode.json）づくりと、できた mp4 の組みこみを担当。

- PC の環境：作業場所 `C:\work\daniel\darwin`、Python `C:\Users\genji\AppData\Local\Programs\Python\Python310\python.exe`
- ugoira：`C:\Users\genji\OneDrive\デスクトップ\ugoira`（h3.py、COLAB_START.md）、`tools/comfy_h3.py`
- Colab A100 ハイメモリ、モデルは MyDrive/h3_models。HIGH_VRAM を確認
- コマンド：`--plan`、`--only`、`--check`、`--redo --seed`
- できる場所：`episodes\<名前>\out\clips\<id>.mp4`
- **トンネル URL は第三者に使われうる。コミット・ログ・config には書かない**
- **URL は環境変数で渡す（スクリプトと同じシェルで設定する）：`$env:UGOIRA_COMFY_URL = "<受け取った URL>"`**
- **生成が全部終わったら、必ず「ランタイム > 接続解除して削除」を頼む（接続中はずっと課金される）**
- **コマンドは Claude（あなた）が実行する。ユーザーに PowerShell を打たせない**
- H3 のルール
  - 1本12秒まで（最大277フレーム）、フレーム数は 17k+5、24fps
  - 真っ黒になったら seed を変えて2回まで作り直す
  - LoRA lightx2v 4 step。chest / expressive / add_style は False。音楽はなし
  - video_prompt は英語1〜4文：カメラ＋動き、1ショット
  - 小さな動きには「Movement starts immediately in the first frame.」を足す
  - soundscape は言葉・音楽なし
  - 開始の絵＝動き出す直前のコマ。絵の中の文字・ロゴは崩れる
  - 品質は最低限でよい（ユーザー指示）

## 次にやること（新しいセッション）
1. 参考動画の分析を読み、チャンネル名・シリーズ名・お題の候補をユーザーに出す（ユーザーと決める）
2. 第1話の台本（一人称・約20分）と画像プロンプト（約200枚）を作る
3. 声 → 時間割 → 「最初の1分＋ところどころ」の H3 計画（episode.json）
4. 絵はユーザーが Google ドライブに置く → 取りこみ → H3 は PC 側で → 書き出し → サムネ → 概要欄

## 進みぐあい（2026-12-02）
- 決定：チャンネル「住みこみ還暦ものがたり」／シリーズ「60代、住みこみで働いてみた」／第1話「冬の酒蔵」（`PROPOSAL.md`）
- 参考動画4本の「動く絵」の分析：`ref/MOTION_SUMMARY.md`（AI で人物を動かすのは最初の約1分に集中）
- 第1話：`ep01/script.txt`（台本・約20分・206カット）、`ep01/images.py` → `prompts.md`（絵199枚＋サムネ2枚）・`images.json`、`config.json`（声の割り当て）
- 次：ユーザーが台本を確認 → story.py 等を newch にコピーして声 → 時間割 → H3 計画（最初の1分＋ところどころ）
- 2026-12-06：道具を narou からコピー（story.py / gemini_voice.py / render.py / thumb.py / gdrive_pull.py / audition.py。../bgm・../tts_gemini.py をそのまま使う）
  - 絵：ドライブ https://drive.google.com/drive/folders/1L1bYmR9mu2ju9NS_TFGW-29pq6AScVru の中のフォルダ「１」（ID 1ghUg9mS7dHfFy_vfABLmRcGNnDF0Ff7N）から 188 枚。A01〜A13 も追加され 201 枚そろった
  - 声：Gemini TTS の1日の上限で止まった → 上限が空いたら `python3 story.py ep01`
  - H3 計画：`ep01/h3/make_episode.py` → `episode.json`（20本・見込み約150秒）、手順は `ep01/h3/README.md`。声ができたら make_episode.py を再実行して秒数を確定
