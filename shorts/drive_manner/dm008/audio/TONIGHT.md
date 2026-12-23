# 17:10 からの録り直し（6話と同じ gemini-2.5-pro-preview-tts。1日の上限が17時にもどる）
ユーザー決定（2026-12-24 朝）：「キララはこの低さでいい」。今の12本は approved_kirara/ に保存。
**入れかえてよいのは、イントネーションが不自然な3本だけ（17・23・28）と、警察官の 13・16・25。** ほかのキララ9本は変えない。
1. `python3 one.py takes_low3.json w gemini-2.5-pro-preview-tts 3 17 23 28`
2. `python3 one.py takes_more.json w gemini-2.5-pro-preview-tts 2 13 16 25`
3. 点をつけて選ぶ（pick_low.py の型に w を足す）。低さは今の版に合わせる（まん中 259、低い所 170、高い所 413 Hz 前後）。今の声よりはっきり良い時だけ入れかえる（ab.py・kreview.py で確かめる）。
4. pick.json → polish.py（高さの幅は広げない。deep() は 0〜-1.8 半音）→ ../film/make.sh preview → 目と耳で確かめて送る。上限（per_day）に届いたら止める。
