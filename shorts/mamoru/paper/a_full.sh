#!/bin/bash
# A案：全場面を書き出す（3つずつ並べて）。そろっている場面はとばす。
cd "$(dirname "$0")"
export NODE_PATH=$(npm root -g)
OUT=/home/user/frames/paperA/full4
mkdir -p $OUT
printf "%s\n" s01_open s08_crowd s06_twostep s13_loop s10c_move s05_door s09_bench s10_wall s07_stagger s02_push s12_face s10b_ear s04_choose s04b_other s11_fall \
 | xargs -P 3 -I{} sh -c 'n=$(python3 -c "import json;print(json.load(open(\"a/timing.json\"))[\"{}\"][\"nf\"])"); have=$(ls '$OUT'/{}/f_*.png 2>/dev/null | wc -l); if [ "$have" -ge "$n" ]; then echo skip {}; else node a_render.cjs {} '$OUT'/{} > '$OUT'/{}.log 2>&1; echo done {} $(ls '$OUT'/{}/f_*.png | wc -l)/$n; fi'
