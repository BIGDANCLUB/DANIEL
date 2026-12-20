#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1
mkdir -p .work /home/user/out/drive_manner
python3 edit.py
python3 mix.py
python3 art.py
key=$(sha256sum *.mjs render.cjs .work/art/*.png shots.json captions.json timing.json .work/mouth.json \
 ../../{merge3d,highway3d}/{*.mjs,out/*.glb} ../../cars3d/{*.js,out/van.glb,out/kei_mint.glb} \
 ../../cpp_avatar/{out/minase_v4.vrm,kowamote/{out/kowamote_v1.vrm,player.mjs},kanamori/out/{kanamori_v2.vrm,poses.json},police/*.mjs,police/out/police_v2.vrm} \
 ../../dm002/film/props.mjs ../../draft4_r3/lens.js ../../town3d/out/day.hdr | sha256sum | cut -c1-24)
build(){
    local mode=$1 dir=".work/$1"
    # The 1080p frame cache alone takes about 710 MiB. Re-create a
    # temporary cache after a reboot if its directory has gone away.
    if [[ -L "$dir" && ! -e "$dir" && "$(readlink "$dir")" == /dev/shm/dm004.* ]]; then
        unlink "$dir"
    fi
    if [[ "$mode" == final && ! -e "$dir" && -w /dev/shm ]] &&
        (( $(df -Pk .work | awk 'END {print $4}') < 1048576 &&
           $(df -Pk /dev/shm | awk 'END {print $4}') > 1048576 )); then
        ln -s "$(mktemp -d /dev/shm/dm004.XXXXXX)" "$dir"
    fi
    mkdir -p "$dir"
    if [[ "$(cat "$dir/key" 2>/dev/null || true)" != "$key" ]]; then
        rm -f "$dir"/[0-9][0-9][0-9][0-9].jpg "$dir"/stage.json
    fi
    echo "$key" > "$dir/key"
    node render.cjs "$mode" | tee -a ".work/$mode.log"
    python3 verify.py "$mode"
    if [[ "$mode" == final && -f /home/user/out/drive_manner/dm004_draft4.mp4 ]]; then
        python3 compare_belt.py
    fi
}
case "${1:-all}" in
    preview|final) build "$1";;
    all) build preview; build final;;
    *) echo 'usage: bash make.sh [preview|final|all]' >&2; exit 2;;
esac
