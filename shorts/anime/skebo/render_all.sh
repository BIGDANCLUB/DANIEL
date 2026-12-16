#!/bin/bash
# 全場面を順番に書き出す。済んだ場面は frames/<場面>/.done があればとばす（止まっても続きから再開できる）。
# 場面の中でも、書き出し済みのコマ（f_####.png）はとばす。
# usage: bash render_all.sh [frames フォルダ] [step]
cd "$(dirname "$0")"
OUT=${1:-frames}
STEP=${2:-2}
SCENES=$(python3 -c "
import json; d=json.load(open('voice/timing.json')); s=[]
[s.append(l['scene']) for l in d['lines'] if l['scene'] not in s]; print(' '.join(s))")
for s in $SCENES; do
  if [ -f "$OUT/$s/.done" ]; then echo "skip $s"; continue; fi
  echo "render $s  $(date +%H:%M:%S)"
  python3 film.py "$s" "$OUT/$s" "$STEP" > "$OUT.$s.log" 2>&1 && grep -q "rendered" "$OUT.$s.log" && touch "$OUT/$s/.done" && rm -f "$OUT.$s.log" || { echo "FAILED $s (see $OUT.$s.log)"; exit 1; }
done
echo "all done $(date +%H:%M:%S)"
