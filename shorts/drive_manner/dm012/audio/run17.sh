#!/usr/bin/env bash
# 17時すぎに1回だけ：残りの声を録る（あるファイルは作り直さない。1日の上限に届いたら、その日はくり返さない）
cd "$(dirname "$0")"; G=/home/user/DANIEL/.claude/skills/gemini-tts-batch/scripts/gemini_tts_batch.py
for k in a b c; do timeout 1500 python3 $G tts_$k.json > takes/$k.log 2>&1 & done; wait; tail -qn1 takes/[abc].log; ls takes/*_[abc].wav | wc -l
