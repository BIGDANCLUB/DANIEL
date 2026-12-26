#!/usr/bin/env bash
# 声を3通りずつ録る（あるファイルは作り直さない）
cd "$(dirname "$0")"; G=/home/user/DANIEL/.claude/skills/gemini-tts-batch/scripts/gemini_tts_batch.py
for w in kanamori kowamote; do for k in a b c; do timeout 1500 python3 $G tts_${w}_$k.json > takes/${w}_$k.log 2>&1 & done; done; wait; tail -qn1 takes/*.log; ls takes/*.wav | wc -l
