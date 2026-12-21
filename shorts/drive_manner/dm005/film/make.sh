#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1
export JOBS=${JOBS:-2}
mkdir -p .work /home/user/out/drive_manner
python3 edit.py
python3 mix.py
python3 art.py
# Invalidate frame caches when any animation, asset, audio timing or caption changes.
key=$(sha256sum *.mjs render.cjs .work/art/*.png .work/{sound,mouth}.json shots.json captions.json timing.json \
 ../../{oneway3d,merge3d,highway3d,slope3d}/*.mjs ../../{oneway3d,merge3d,highway3d}/out/*.glb \
 ../../oneway3d/out/checks.json ../../cars3d/{*.js,out/van.glb} ../../town3d/out/day.hdr \
 ../../cpp_avatar/{kanamori/out/{kanamori_v2.vrm,poses.json},kowamote/{out/kowamote_v1.vrm,player.mjs},staff/{out/staff_v2.vrm,player.mjs}} ../../draft4_r3/lens.js | sha256sum | cut -c1-24)
build(){
 local mode="$1" dir=".work/$1"
 if [[ -d "$dir" && "$(cat "$dir/key" 2>/dev/null || true)" != "$key" ]]; then
   mv "$dir" "$(mktemp -d ".work/previous-$mode.XXXXXX")/cache"
 fi
 mkdir -p "$dir"
 echo "$key" > "$dir/key"
 node render.cjs "$mode" | tee -a ".work/$mode.log"
 python3 verify.py "$mode"
}
case "${1:-all}" in
 preview|final) build "$1";;
 all) build preview; build final;;
 *) echo 'usage: ./make.sh [preview|final|all]' >&2; exit 2;;
esac
