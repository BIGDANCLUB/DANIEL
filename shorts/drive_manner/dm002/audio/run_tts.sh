#!/bin/bash
# DM-002 の声を gemini-tts-batch スキルで作る（仮の声→本番の声）。リポジトリの先頭から: bash shorts/drive_manner/dm002/audio/run_tts.sh
set -e
cd "$(dirname "$0")"
S=../../../../.claude/skills/gemini-tts-batch/scripts
python3 build_tts_lines.py --move-temp
python3 $S/gemini_tts_batch.py tts_lines.json
for r in 1 2 3 4 5; do
  python3 $S/verify_lines.py tts_lines.json | tee verify.log
  grep -q "作り直す 0" verify.log && break
  TTS_BATCH=1 python3 $S/gemini_tts_batch.py tts_lines.json
done
python3 sync_meta.py
