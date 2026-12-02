# ないシリーズ（偉人の「なぜ〇〇しなかったのか」）引き継ぎメモ

このフォルダは「ないシリーズ」の下書き（第1話：徳川慶喜「最後の将軍は、なぜ戦わなかったのか」）。
ここから先は別セッションで管理する。構成はユーザーが改めて指示する予定（今の台本は仮）。

## 今あるもの（下書き）
- `script.txt` 台本（約15〜16分ぶん。史実の年齢・年代は確認済み。説が分かれる所は「〜と伝わる」「〜とされる」）
- `slides.json` 解説スライド2枚（なぜ戦わなかったのか／慶喜に学ぶ第二の人生）
- `config.json` 声（Gemini TTS。ナレーターは老後シリーズと同じ Rasalgethi）・BGM
- `images.py` → `prompts.md`（人物6＋場面48、明治天皇の顔は描かない）・`images.json`
- 声はまだ作っていない（老後シリーズの自動の声づくりの予定からは外してある）

## 使えるしくみ（老後シリーズと共通、`shorts/rogo/`）
- `story.py epXX` 声づくりと時間割（`--sample N` で最初の N 章だけ）
- `gemini_voice.py` 同じ声の文をまとめて読ませて切り分ける（Gemini TTS の回数節約）
- `render.py epXX` 場面ごとに書き出し（止まっても続きから）
- `thumb.py epXX` サムネ（`thumb.json`）
- `gdrive_pull.py epXX <共有フォルダURL>` Google ドライブから絵を取りこむ
- 参考元の分析：`REFERENCE.md`、ジャンル調査：`research/manga_videos_2026-12.json`

## 注意
- Gemini TTS は無料枠だと1日の上限がある（1話で約30〜50回の生成）。
- 別のフォルダ（例：`shorts/nai/`）に移すときは、`story.py` などが `shorts/rogo/` を前提にしている点に注意（`HERE` と `../bgm`、`../tts_gemini.py` の参照）。
