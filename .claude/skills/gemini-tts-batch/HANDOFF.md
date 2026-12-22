（ほかのセッションに、このままコピペして渡す）

Gemini TTS で声を作るときは、24行まとめて読ませるスキル「gemini-tts-batch」を使ってください。1行ずつ頼むとすぐ1日の上限に届くためです。

1. スキルを取ってくる（リポジトリ BIGDANCLUB/DANIEL のブランチ claude/nifty-darwin-y0xdt5 にあります）：
   git fetch origin claude/nifty-darwin-y0xdt5
   git checkout origin/claude/nifty-darwin-y0xdt5 -- .claude/skills/gemini-tts-batch
   （このセッションのブランチにコミットして push しておく）
2. .claude/skills/gemini-tts-batch/SKILL.md を全部読み、そのとおりにする：
   - 台本から lines.json（voices と lines）を作る
   - python3 .claude/skills/gemini-tts-batch/scripts/gemini_tts_batch.py lines.json で、同じ声の文を24行ずつまとめて作る
   - python3 .claude/skills/gemini-tts-batch/scripts/verify_lines.py lines.json で1行ずつ聞きくらべ、「作り直す 0」になるまで TTS_BATCH=4 で作り直す（最大5回、バックグラウンドで）
3. GEMINI_API_KEY は、あるかどうかと長さだけ確かめ、値は表示しない。
4. 1日の上限（429 per_day）で止まったら、日本時間の17時10分ごろに send_later で再開を予約する。上限の日にくり返し実行しない。
5. すでに自前の TTS の仕組みがあるなら、それを置きかえず、「24行ずつまとめる→無音で切る→全体を1回書き起こして確かめる→失敗は半分に分けて作り直す」の部分だけを取り入れる。
