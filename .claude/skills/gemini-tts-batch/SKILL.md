---
name: gemini-tts-batch
description: Gemini TTS で台本の声を作るとき、同じ声の文を12行ずつまとめて1回で読ませ、無音で1行ずつの WAV に切り分ける（API の回数と1日の上限を約12分の1に節約）。作ったあと1行ずつ Gemini に聞かせて台本とくらべ、ずれた行だけ作り直す。Gemini で読み上げ・ナレーション・セリフの音声を作るとき、1日の上限（429 per_day）で止まったときに使う。
---

# Gemini TTS を12行ずつまとめて作る

Gemini TTS は1行ずつ頼むと、すぐに1日の上限（`429 ... per_day`）に届く。
このスキルでは、**同じ声の文を最大12行まとめて1回で読ませ**、行と行の間の無音で切り分けて1行ずつの WAV にする。1回で12行作れるので、上限まで作れる量が約12倍になる。

## 仕組み
1. 声（話す人）ごとに、台本の順で最大12行ずつまとめる（13行なら7＋6のように大きさをそろえる）。
2. プロンプトで「行と行の間は2秒の完全な無音」「指示文は読まない」と指示し、TRANSCRIPT に行を並べて1回で読ませる。
3. 長い無音から順に「行数−1」か所を選んで切る。だめなら文字数の比率で切れ目を探す。各行の長さが文字数と合わなければ失敗とする。
4. まとまり全体を1回だけ書き起こし、台本とくらべる（指示文を読んだ・読み落とした、を弾く）。
5. 失敗したまとまりは半分に分けて作り直す（1行まで）。
6. 全部できたら `verify_lines.py` で1行ずつ聞き直し、ずれた行の WAV を消して、1行ずつ作り直す。

## 使い方

### 1. lines.json を作る
台本から、次の形の JSON を作る（`out` は lines.json からの相対パス）。

```json
{
  "model": "gemini-3.8-flash-tts",
  "batch": 12,
  "common": "日本語の朗読。若干速めのテンポ（1秒に約4.5文字）で、間延びしないこと。",
  "voices": {
    "N":  {"gemini": "Rasalgethi", "style": "# AUDIO PROFILE\n55歳前後の日本人男性ナレーター。温かく穏やか。"},
    "朋子": {"gemini": "Callirrhoe", "style": "# AUDIO PROFILE\n65歳の日本人女性。明るく早口。"}
  },
  "lines": [
    {"who": "N",  "say": "3割引で、安く旅をするはずだった。", "out": "voice/0001.wav"},
    {"who": "朋子", "say": "うちは、14回よ。", "tone": "思わず身をのりだして", "out": "voice/0002.wav"}
  ]
}
```

- `say` は読ませる文（読み方を変えたいときは、ひらがなで書いたものを `say` に入れ、字幕用の文は `text` に入れる）。
- `tone` はその行の演技の指示（なくてよい）。
- すでにある WAV は作らない。作り直したい行は WAV を消す。

### 2. まとめて作る（12行ずつ）
```bash
python3 .claude/skills/gemini-tts-batch/scripts/gemini_tts_batch.py path/to/lines.json
```

### 3. 確かめて、ずれた行だけ作り直す
```bash
for r in 1 2 3 4 5; do
  python3 .claude/skills/gemini-tts-batch/scripts/verify_lines.py path/to/lines.json | tee /tmp/v.log
  grep -q "作り直す 0" /tmp/v.log && break
  TTS_BATCH=1 python3 .claude/skills/gemini-tts-batch/scripts/gemini_tts_batch.py path/to/lines.json
done
```
- 作り直しは1行ずつ（`TTS_BATCH=1`）。まとめると、同じ失敗をくり返しやすいため。
- 長い処理なので、バックグラウンドで回す。

## 守ること
- APIキーは環境変数 `GEMINI_API_KEY`。**あるかどうかと長さだけ確かめ、値は表示しない。**
- 1日の上限で止まったら、作れた分は残っている。上限が空く時刻（太平洋時間の0時。日本時間の17時ごろ）に、同じコマンドで続きから作れる。`send_later` で再開を予約しておくとよい。
- 上限に届いた日にくり返し実行しない（失敗も回数に数えられる）。
- 必要なもの：Python 3、numpy、ffmpeg（verify_lines.py だけ）。

## このリポジトリで使っている例
`shorts/rogo/gemini_voice.py`（老後シリーズ。`config.json` の `tts_batch: 12`）が同じ仕組み。`TTS_BATCH=1` で1行ずつに切りかえられる。
