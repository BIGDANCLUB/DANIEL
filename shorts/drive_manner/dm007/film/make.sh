#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1
export JOBS=${JOBS:-2}
mkdir -p .work /home/user/out/drive_manner
case "${1:-all}" in
  preview|final) modes=("$1");;
  all) modes=(preview final);;
  *) echo 'usage: ./make.sh [preview|final|all]' >&2; exit 2;;
esac

python3 edit.py
python3 mix.py
node audit.cjs
python3 art.py
# Keep incomplete frames for a restart only while the cut, picture and sound match.
key=$(sha256sum *.mjs render.cjs .work/art/*.png .work/mouth.json shots.json captions.json timing.json \
  ../../{exit3d,merge3d,highway3d}/*.mjs ../../{exit3d,highway3d}/out/*.glb \
  ../../merge3d/out/driver.glb ../../town3d/out/day.hdr ../../cars3d/{*.js,out/kei_mint.glb,out/van.glb} \
  ../../cpp_avatar/{kanamori/out/{kanamori_v2.vrm,poses.json},out/minase_v6.vrm,v6/angle/angle.mjs,mobs/*.mjs,mobs/out/mob{1,2,3}_v1.vrm} \
  | sha256sum | cut -c1-24)
for mode in "${modes[@]}"; do
  dir=".work/$mode"
  mkdir -p "$dir"
  if [[ "$(cat "$dir/key" 2>/dev/null || true)" != "$key" ]]; then
    python3 cleanup.py "$mode"
  fi
  printf '%s\n' "$key" > "$dir/key"
  node render.cjs "$mode" | tee ".work/$mode.log"
  python3 verify.py "$mode"
  python3 cleanup.py "$mode"
done
python3 cleanup.py art
if [[ "${1:-all}" == all ]]; then python3 compare.py; fi
