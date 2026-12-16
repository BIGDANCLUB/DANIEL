#!/bin/bash
# DM-003 の声を gemini-tts-batch スキルで作る。リポジトリの先頭から: bash shorts/drive_manner/dm003/audio/run_tts.sh
set -e
cd "$(dirname "$0")"
S=../../../../.claude/skills/gemini-tts-batch/scripts
# 仮の声（temp_lines.txt）は作り直しの対象にする
if [ -f temp_lines.txt ]; then mkdir -p lines/temp; while read f; do [ -n "$f" ] && [ -f "$f" ] && mv "$f" lines/temp/; done < temp_lines.txt; rm temp_lines.txt; fi
python3 $S/gemini_tts_batch.py tts_lines.json
for r in 1 2 3 4 5; do
  python3 $S/verify_lines.py tts_lines.json | tee verify.log
  grep -q "作り直す 0" verify.log && break
  TTS_BATCH=1 python3 $S/gemini_tts_batch.py tts_lines.json
done
python3 sync_meta.py
