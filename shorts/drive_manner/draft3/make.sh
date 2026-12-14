#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
mode=${1:-preview}
case "$mode" in preview|final|final_b) ;; *) echo 'preview / final / final_b'; exit 2;; esac
mkdir -p .work
python3 timeline.py
python3 art.py
python3 -B geometry.py "$mode"
python3 mix.py
node render.cjs "$mode" | tee -a ".work/$mode.log"
bash mux.sh "$mode" | tee ".work/${mode}_mux.log"
python3 verify.py "$mode"
if [ "$mode" = preview ]; then bash boarding.sh; fi
