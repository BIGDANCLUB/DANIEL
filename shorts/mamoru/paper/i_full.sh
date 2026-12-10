#!/bin/bash
# MI-001：全場面を書き出す（3つずつ）。そろっている場面はとばす。
cd "$(dirname "$0")"
export NODE_PATH=$(npm root -g) PAGE=i
OUT=${OUT:-/home/user/frames/mi001/full}
mkdir -p $OUT
printf "%s\n" s01_dakimakura s02_pocket s03_arm s04_xr s05_remote s06_sum \
 | xargs -P 3 -I{} sh -c 'n=$(python3 -c "import json;print(json.load(open(\"i/timing.json\"))[\"{}\"][\"nf\"])"); have=$(ls '$OUT'/{}/f_*.png 2>/dev/null | wc -l); if [ "$have" -ge "$n" ]; then echo skip {}; else node a_render.cjs {} '$OUT'/{} > '$OUT'/{}.log 2>&1; echo done {} $(ls '$OUT'/{}/f_*.png | wc -l)/$n; fi'
