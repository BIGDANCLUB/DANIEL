#!/bin/bash
# Rebuild from v3.2 assets. All intermediate files live in draft4_r1.
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p .work ../compare
python3 edit.py
python3 -B ../draft3/geometry.py final_b
python3 mix.py
node render.cjs final_b | tee .work/render.log
bash mux.sh
python3 verify.py
