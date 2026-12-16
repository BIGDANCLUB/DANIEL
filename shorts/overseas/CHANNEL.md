# 海外向けチャンネル：Paws & Plans（2026-12-13 決定）

## 名前
- チャンネル名：**Paws & Plans**（肉球と設計図）
- ハンドルの案：`@pawsandplans`（2026-12-13 に YouTube のページが「見つからない」と返すのを確かめた。商標と、ほかの SNS での重なりは調べていない。取る前にもう一度確かめる）
- 中身：動物に関わる物の作り方を、3D アニメで見せる。英語のナレーションと英語の字幕。

## 動画の型（1本目の犬小屋 DH-001 で決めたこと）
- **出だしの型（2026-12-13 に決定。3本目から必ず使う）**：「ただの◯◯でも、◯◯すれば、それはもう◯◯だ。だが…」。参考は、ただのモノ工房「ただのドラム缶を露天風呂にする方法」（題名とサムネイルだけ確かめた。文は写さない）。
  - 英語の形：**"Even a plain [ただの物], once you [一つの動作], is already a [できあがった物]. But..."**
  - 1文目で「ただの物」に一つだけ手を入れ、「もうできた」と言い切る。絵も 3〜5 秒でそこまで見せる。
  - "But" のすぐあとに、最初の問題を絵で見せる（4拍の1つ目につなぐ）。
  - 例：巣箱 "Even a plain wooden box, once you drill a hole in it, is already a birdhouse. But..."／猫の冬の箱 "Even a plastic storage bin, once you cut a door in it, is already a cat shelter. But..."／にわとり小屋 "Even a garden shed, once you add a perch, is already a chicken coop. But..."
  - 題名も同じ考えで付けてよい（例："How to Turn a Plain Box Into a Birdhouse"）。
- 最初の一文の「ただの物」の中に、あとで問題になる点を仕込む（例：入口がまん中にある箱）。
- どの項目も4拍：**困る → 一つ直す → 同じ条件で解決 → 名前を付ける**。次の問題は、直したあとの物で起きる。
- いちばん大事な工夫は終盤の山場にし、一度では解決させない。
- 終わりは「見ている人が今日できること」と、動物の安全のための一言。最後は言いかけで止めて、出だしにつなぐ。
- 字幕：Figtree Black、1語ずつ。上に白い見出し、要所に黄色の名前。BGM なし、声（Gemini TTS の Orus）と効果音。
- **画面の使い方（2026-12-16 に決定）**：絵は 1080x1920 の画面いっぱいに描く。字幕用の色の帯、上下の余白の帯、いちばん下の小物だけの段は作らない。字幕は絵の上（高さ約74%）にのせ、後ろは床や天板などの平らな面にする。第8話（金魚）の最初の版が帯つきの構図になり、描き直した。
- 事実は題材ごとに `FACTS.md` を作って確かめる。動物の安全に関わる所は、参考動画よりはっきり言う。

## チャンネル概要欄（英語。2026-12-13 に2本目に合わせて直した）
```
Every good pet home starts with a problem.

Too big to stay warm. A wheel too small to run in. A door in exactly the wrong spot. On Paws & Plans, we build homes for animals one fix at a time, in cozy 3D animation, so you can see why each part is there.

Doghouses, hamster homes, birdhouses, cat shelters, coops and more. One small problem, one small fix, one happy animal.

Got something you'd like to see built? Tell us in the comments.

These are simplified animations. Sizes and materials depend on your animal and your climate. When in doubt, ask your vet.
```

## アイコンとバナー（決定）
- アイコン：**C（顔だけ、青緑の背景、耳に鉛筆）** → `shorts/overseas/channel/icon_C.png`（800x800）
- バナー：**A（設計図 → 本物）** → `shorts/overseas/channel/banner_A.png`（2560x1440）
- どちらも、新しいコーギー（A「まんまる」）で描いた版。前のコーギーの版は `shorts/overseas/channel/v1/` にある。

## 短い紹介文（1行）
We build better homes for animals, one fix at a time.

## チャンネルのキーワード
doghouse, dog house, pet DIY, how it's built, animal shelter design, nest box, rabbit hutch, chicken coop, cat shelter, 3D animation, explained, corgi

## 次の題材の候補（まだ決めていない）
- 鳥の巣箱（穴の大きさ、止まり木を付けない理由、水ぬき、掃除口）
- 外で暮らす猫の冬の箱（入口の大きさ、わら、出口を二つにするか）
- うさぎ小屋（床、かじり対策、日よけ、掘って逃げる対策）
- にわとり小屋（止まり木、産卵箱、通気、外敵対策）

## 声の作り方（2026-12-16 に決めた）
Gemini TTS は、段落を 1 つずつ頼むと、すぐ 1 日の上限（`429 per_day`）に届く。第 5 話と第 6 話は、そのせいで一度、軽いモデル（Flash Lite TTS）の声になった（あとで録り直した）。今後は、**まとめて読ませる**。

- 仕組み：今までの声づくり（`doghouse/voice.py` と各話の `record.py`）はそのまま使い、録音の前に `shorts/overseas/voice_batch.py` の `prefill(vo, BREAKS)` を 1 回よぶ。まだ WAV がない段落を最大 12 個まとめて 1 回で読ませ、段落ごとに切って、`vo.record` と同じ名前で置く。`vo.record` は WAV を見つけるので、TTS をよばない。
- 流れ：12 個ずつまとめる → 切る（語の時刻合わせで段落の境目を見つける。だめなら無音で切る）→ 全体を 1 回書き起こして確かめる → 失敗は半分に分けて作り直す → 段落を 1 つずつ書き起こして確かめ、ずれた段落だけ 1 個で作り直す。
- もとのスキルは `.claude/skills/gemini-tts-batch/`（日本語の台本用）。英語の回では、上の `voice_batch.py` を使う。
- 各話の `record.py` に入れる形：
  ```python
  sys.path.insert(0, str(HERE.parent))   # shorts/overseas
  import voice_batch
  voice_batch.prefill(vo, BREAKS)        # このあと、今までどおり vo.record(a, b, take)
  ```
- **1 日の上限に当たったら、その日はくり返し実行しない**（失敗も回数に数えられる）。軽いモデルに切りかえず、声の段階で止めて報告する。上限は太平洋時間の 0 時（日本時間の 17 時ごろ）に空くので、Claude が日本時間の 17 時 10 分ごろに再開を予約する。
- `GEMINI_API_KEY` は、あるかどうかと長さだけ確かめる。値は表示しない。
- 試した結果（2026-12-16、第 6 話の台本、軽いモデル）：9 段落 478 語を 1 回で読ませ、8 段落がそのまま合格。残り 1 段落は読みのゆれ（"why is" → "why's"）で、1 個だけ作り直しになる。つまり 9 回以上だった TTS が 2 回ですむ。軽いモデルは「段落の間を 2 秒あける」を守らなかったので（すき間は 0.4〜0.9 秒）、無音ではなく語の時刻合わせで切る形にした。いつもの声のモデルでの結果は下。
- いつもの声のモデル（Flash TTS、Orus）での結果（2026-12-16、上限が空いたあと）：第 5 話は TTS 2 回（まとめ読みで 9 段落中 8 段落が合格、1 段落を録り直し）。第 6 話は TTS 3 回（まとめ読みは 9 段落とも段落ごとの確かめに合格。全編を通した書き起こしで 2 段落に読みのゆれが出たので、その 2 段落を録り直し）。どちらも上限には当たらなかった。第 5 話と第 6 話は、この声で作り直してある（軽いモデルの版は `CS-005_lite.mp4`、`RB-006_lite.mp4`）。

