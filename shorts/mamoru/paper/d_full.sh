#!/bin/bash
# MM-002：全場面を書き出す（3つずつ）。そろっている場面はとばす。
cd "$(dirname "$0")"
export NODE_PATH=$(npm root -g) PAGE=d
OUT=${OUT:-/home/user/frames/mm002/full}
mkdir -p $OUT
printf "%s\n" s01_open s02_drowsy s03_case s04_arrest s06_why s07_choose s07b_share s07c_ride s08_bottle s08b_eye s09_stop s09b_key s10_call s10b_pickup s10c_gps s11_police s11b_cup s11c_friend s12_face s13_loop \
 | xargs -P 3 -I{} sh -c 'n=$(python3 -c "import json;print(json.load(open(\"d/timing.json\"))[\"{}\"][\"nf\"])"); have=$(ls '$OUT'/{}/f_*.png 2>/dev/null | wc -l); if [ "$have" -ge "$n" ]; then echo skip {}; else node a_render.cjs {} '$OUT'/{} > '$OUT'/{}.log 2>&1; echo done {} $(ls '$OUT'/{}/f_*.png | wc -l)/$n; fi'
