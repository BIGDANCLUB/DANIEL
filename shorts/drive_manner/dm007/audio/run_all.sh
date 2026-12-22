#!/bin/bash
cd "$(dirname "$0")"; S=/home/user/DANIEL/.claude/skills/gemini-tts-batch/scripts
python3 $S/gemini_tts_batch.py tts_lines.json 2>&1 | tail -15
for r in 1 2 3; do python3 $S/verify_lines.py tts_lines.json > verify.log 2>&1; tail -4 verify.log; grep -q "作り直す 0" verify.log && break; grep -q per_day verify.log && break
TTS_BATCH=1 python3 $S/gemini_tts_batch.py tts_lines.json 2>&1 | tail -5; done; python3 sync_meta.py
