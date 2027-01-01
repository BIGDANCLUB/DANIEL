#!/usr/bin/env bash
# ./make.sh preview|final  声・台本・絵が変わったら、コマは全部かき直す
set -euo pipefail; cd "$(dirname "$0")"; m=${1:-preview}; export OPENBLAS_NUM_THREADS=1 JOBS=${JOBS:-2}
python3 edit.py; python3 mix.py; python3 art.py; mkdir -p .work/$m
key=$(cat film.mjs render.cjs shots.json timing.json .work/mouth.json ../../safe.{mjs,json} $([[ $m == final ]] || echo captions.json .work/art/*.png) ../../yuki3d/{stage,views,cameras,cast}.mjs ../../cars_v2/*.mjs ../../cars_v2/out/van_v2.glb ../../cpp_avatar/minase8.mjs ../../cpp_avatar/coat_minase/{look.mjs,out/coat_minase_v1.vrm} ../../cpp_avatar/kanamori_v3/{look.mjs,out/kanamori_v3.vrm} ../../cpp_avatar/cast_v2/{look.mjs,out/mob1_v2.vrm,out/mob2_v2.vrm,out/police_v3.vrm} ../../snow3d/views.mjs ../../snow3d/out/*.glb | sha256sum | cut -c1-24)
[[ "$(cat .work/$m/key 2>/dev/null || true)" == "$key" ]] || { rm -f .work/$m/*.jpg .work/$m/*.json; echo "$key" > .work/$m/key; }
node render.cjs $m > .work/$m.log 2>&1 || { tail -5 .work/$m.log; exit 1; }
python3 finish.py $m
