#!/usr/bin/env bash
# 正しいアクセントを守る録り直し：1本ずつ6通り
cd "$(dirname "$0")"; for i in 0 1 2 3; do timeout 1500 python3 one.py tts_n$i.json p gemini-2.5-pro-preview-tts ${1:-6} > takes/n$i.log 2>&1 & done; wait; cat takes/n?.log | cut -c1-200; ls takes/*_np?.wav | wc -l
