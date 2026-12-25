#!/usr/bin/env bash
# 17時すぎに1回だけ：残りの声を録る（1日の上限に届いたら、その日はくり返さない）
cd "$(dirname "$0")"; G=/home/user/DANIEL/.claude/skills/gemini-tts-batch/scripts/gemini_tts_batch.py
for k in d g e f; do timeout 400 python3 $G tts_$k.json > takes/$k.log 2>&1 & done; wait; tail -qn1 takes/[dgef].log
for n in 01 04b 05b 06 07 07b 10b 11b 13 17b 18b 19b 22b 23; do echo "$n: $(ls takes/${n}_*_[d-h].wav 2>/dev/null | wc -l)"; done
