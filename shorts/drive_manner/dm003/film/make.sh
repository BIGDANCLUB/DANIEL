#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1
mkdir -p .work /home/user/out/drive_manner
python3 edit.py
python3 art.py
key=$(sha256sum timing.json shots.json captions.json .work/mouth.json *.mjs render.cjs .work/art/*.png \
  ../../dm002/film/props.mjs ../../draft4_r3/lens.js ../../highway3d/*.mjs \
  ../../slope3d/{*.mjs,out/*.glb} ../../cars3d/{*.js,out/van.glb,out/kei_mint.glb} \
  ../../cpp_avatar/{out/minase_v3.vrm,kanamori/out/{kanamori_v1.vrm,poses.json}} \
  ../../town3d/out/day.hdr | sha256sum | cut -c1-24)
build(){
    local mode=$1
    local dir=".work/$mode"
    if [[ -d "$dir" && "$(cat "$dir/key" 2>/dev/null || true)" != "$key" ]]; then
        mv "$dir" "$dir-$(date +%s%N)"
    fi
    mkdir -p "$dir"
    echo "$key" > "$dir/key"
    node render.cjs "$mode" | tee -a ".work/$mode.log"
    python3 mix.py
    python3 verify.py "$mode"
}
case "${1:-all}" in
    preview|final) build "$1";;
    all) build preview; build final;;
    *) echo 'usage: bash make.sh [preview|final|all]' >&2; exit 2;;
esac
