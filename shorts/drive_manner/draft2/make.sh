#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
mode=${1:-preview}
case "$mode" in preview|final) ;; *) echo 'preview / final'; exit 2;; esac
mkdir -p .work
python3 speech.py
python3 mix.py
node render.cjs "$mode" | tee -a ".work/$mode.log"
bash mux.sh "$mode" | tee ".work/${mode}_mux.log"
python3 review.py "$mode" --mp4
python3 verify.py "$mode"
