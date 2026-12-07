#!/bin/bash
# A案：全場面を書き出す（3つずつ並べて）。そろっている場面はとばす。
cd "$(dirname "$0")"
export NODE_PATH=$(npm root -g)
OUT=/home/user/frames/paperA/full3
mkdir -p $OUT
printf "%s\n" s02_push s08_crowd s11_fall \
 | xargs -P 3 -I{} sh -c 'n=$(python3 -c "import json;print(json.load(open(\"a/timing.json\"))[\"{}\"][\"nf\"])"); have=$(ls '$OUT'/{}/f_*.png 2>/dev/null | wc -l); if [ "$have" -ge "$n" ]; then echo skip {}; else node a_render.cjs {} '$OUT'/{} > '$OUT'/{}.log 2>&1; echo done {} $(ls '$OUT'/{}/f_*.png | wc -l)/$n; fi'
