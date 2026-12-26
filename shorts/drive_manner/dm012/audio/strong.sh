#!/usr/bin/env bash
# 抑揚を強くした録り直し：1本ずつ3通り
cd "$(dirname "$0")"; for i in 0 1 2; do timeout 1200 python3 one.py tts_s$i.json p gemini-2.5-pro-preview-tts 3 > takes/s$i.log 2>&1 & done; wait; cat takes/s?.log | cut -c1-300; ls takes/*_sp?.wav | wc -l
