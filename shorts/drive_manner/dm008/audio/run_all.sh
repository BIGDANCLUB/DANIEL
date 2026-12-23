#!/bin/bash
cd "$(dirname "$0")"; S=/home/user/DANIEL/.claude/skills/gemini-tts-batch/scripts
# 仮の声は作り直しの対象にする
if [ -f temp_lines.txt ]; then mkdir -p lines/temp; while read f; do [ -f "$f" ] && mv "$f" lines/temp/; done < temp_lines.txt; rm temp_lines.txt; fi
python3 $S/gemini_tts_batch.py tts_lines.json 2>&1 | grep -v '^ *$' | tail -40
for r in 1 2 3; do python3 $S/verify_lines.py tts_lines.json > verify.log 2>&1; grep '^NG' verify.log; tail -1 verify.log; grep -q "作り直す 0" verify.log && break; grep -q per_day verify.log && break
TTS_BATCH=1 python3 $S/gemini_tts_batch.py tts_lines.json 2>&1 | tail -5; done; python3 sync_meta.py
