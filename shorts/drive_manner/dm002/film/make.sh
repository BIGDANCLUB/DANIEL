#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p .work /home/user/out/drive_manner
export OPENBLAS_NUM_THREADS=1
python3 edit.py
python3 art.py
key=$(sha256sum timing.json shots.json .work/mouth.json *.mjs render.cjs .work/art/*.png ../../draft4_r3/lens.js ../../highway3d/*.mjs | sha256sum | cut -c1-24)
build() {
    local mode=$1
    local directory=".work/$mode"
    if [[ -d "$directory" && "$(cat "$directory/key" 2>/dev/null || true)" != "$key" ]]; then
        mv "$directory" "$directory-$(date +%s%N)"
    fi
    mkdir -p "$directory"
    echo "$key" > "$directory/key"
    node render.cjs "$mode" | tee -a ".work/$mode.log"
    python3 mix.py
    python3 verify.py "$mode"
}
case "${1:-all}" in
    preview|final) build "$1";;
    all) build preview; build final;;
    *) echo 'usage: bash make.sh [preview|final|all]' >&2; exit 2;;
esac
