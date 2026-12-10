#!/bin/bash
# MM-003：全場面を書き出す（3つずつ）。そろっている場面はとばす。
cd "$(dirname "$0")"
export NODE_PATH=$(npm root -g) PAGE=t
OUT=${OUT:-/home/user/frames/mm004/full}
mkdir -p $OUT
printf "%s\n" s00_hook s01_open s02_find s03_case s03b_notice s04_after s04b_arrest s06_alert s06b_scan s07_car s07b_bag s08_photo s08b_police s09_home s10_share s11_police s12_face s13_loop \
 | xargs -P 3 -I{} sh -c 'n=$(python3 -c "import json;print(json.load(open(\"t/timing.json\"))[\"{}\"][\"nf\"])"); have=$(ls '$OUT'/{}/f_*.png 2>/dev/null | wc -l); if [ "$have" -ge "$n" ]; then echo skip {}; else node a_render.cjs {} '$OUT'/{} > '$OUT'/{}.log 2>&1; echo done {} $(ls '$OUT'/{}/f_*.png | wc -l)/$n; fi'
