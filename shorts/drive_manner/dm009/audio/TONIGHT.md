# 17:10 から（9話の声の残り）
1. `python3 one.py takes_kanamori.json z gemini-3.8-flash-tts 2 01 02 13 22 23 25`（5話と同じ声のモデル。22・23・25 は今ほかのセリフの仮の声）。必要なら 3.1-flash（y）でも。
2. `python3 one.py takes_kirara.json y gemini-3.1-flash-tts-preview 4 08 15 18 24`（FROM=2。弱い所だけ）
3. pick.py → pick.json（22・23・25 の仮を必ず入れかえる）→ polish.py → ../film/edit.py（59秒以内。目標52〜56秒）→ make.sh preview
