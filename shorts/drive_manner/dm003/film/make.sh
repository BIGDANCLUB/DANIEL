#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1
mkdir -p .work /home/user/out/drive_manner
python3 edit.py
python3 art.py
assets=$(sha256sum *.mjs render.cjs .work/art/*.png \
  ../../dm002/film/props.mjs ../../draft4_r3/lens.js ../../highway3d/*.mjs \
  ../../slope3d/{*.mjs,out/*.glb} ../../cars3d/{*.js,out/van.glb,out/kei_mint.glb} \
  ../../cpp_avatar/{out/minase_v4.vrm,kanamori/out/{kanamori_v2.vrm,poses.json}} \
  ../../cpp_avatar/police/{*.mjs,out/police_v2.vrm} ../../highway3d/out/patrol.glb \
  ../../town3d/out/day.hdr | sha256sum | cut -c1-24)
key=$(sha256sum timing.json shots.json captions.json .work/mouth.json | sha256sum | cut -c1-24)
build(){
    local mode=$1
    local dir=".work/$mode"
    local previous=""
    if [[ -d "$dir" && "$(cat "$dir/key" 2>/dev/null || true)" != "$assets-$key" ]]; then
        previous="$dir-$(date +%s%N)"
        mv "$dir" "$previous"
    fi
    mkdir -p "$dir"
    echo "$assets-$key" > "$dir/key"
    PREVIOUS="$previous" ASSETS="$assets" node render.cjs "$mode" | tee -a ".work/$mode.log"
    python3 mix.py
    python3 verify.py "$mode"
    if [[ "$mode" == final ]]; then python3 compare.py; fi
}
case "${1:-all}" in
    preview|final) build "$1";;
    all) build preview; build final;;
    *) echo 'usage: bash make.sh [preview|final|all]' >&2; exit 2;;
esac
