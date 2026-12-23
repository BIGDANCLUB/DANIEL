# 17:10 からの録り直し（6話と同じ gemini-2.5-pro-preview-tts。1日の上限が17時にもどる）
1. `FROM=0 python3 one.py takes_low3.json w gemini-2.5-pro-preview-tts 2`（キララ12本×2）
2. 警察官 13・16・25：`python3 one.py takes_more.json w gemini-2.5-pro-preview-tts 1 13 16 25`
3. pick_low.py の候補の型を `_kirara_L[wxy]?.wav` にして点をつける → pick.json → polish.py → kreview.py
4. ../film/make.sh preview → 確かめて送る。上限（per_day）に届いたら止める。
キララの決まり（ユーザー 2026-12-24）：高すぎない。高圧的で、低い所もある。イントネーションは自然に。加工（高さの幅を広げる・WORLD）はしない。高さは deep() で 1〜2 半音まで。
目安（6話）：まん中 283、低い所 187、高い所 411 Hz。
