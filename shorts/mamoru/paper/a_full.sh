#!/bin/bash
# A案：全場面を書き出す（3つずつ並べて）。そろっている場面はとばす。
cd "$(dirname "$0")"
export NODE_PATH=$(npm root -g)
OUT=/home/user/frames/paperA/full2
mkdir -p $OUT
printf "%s\n" s01_open s02_push s10_wall s11_fall s07_stagger s12_face s04_choose s06_twostep s04b_other s10b_ear s05_door s10c_move s08_crowd s09_bench s13_loop \
 | xargs -P 3 -I{} sh -c 'n=$(python3 -c "import json;print(json.load(open(\"a/timing.json\"))[\"{}\"][\"nf\"])"); have=$(ls '$OUT'/{}/f_*.png 2>/dev/null | wc -l); if [ "$have" -ge "$n" ]; then echo skip {}; else node a_render.cjs {} '$OUT'/{} > '$OUT'/{}.log 2>&1; echo done {} $(ls '$OUT'/{}/f_*.png | wc -l)/$n; fi'
