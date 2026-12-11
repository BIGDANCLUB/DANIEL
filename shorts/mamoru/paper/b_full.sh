#!/bin/bash
# MM-003：全場面を書き出す（3つずつ）。そろっている場面はとばす。
cd "$(dirname "$0")"
export NODE_PATH=$(npm root -g) PAGE=b
OUT=${OUT:-/home/user/frames/mm005/full}
mkdir -p $OUT
printf "%s\n" s00_hook s01_open s02_glass s02b_stop s03_case s04_after s04b_real s06_check s06b_phone s07_turn s07b_cross s08_store s08b_help s09_call s09b_buzzer s09c_line s10_taxi s11_record s12_face s13_loop \
 | xargs -P 3 -I{} sh -c 'n=$(python3 -c "import json;print(json.load(open(\"b/timing.json\"))[\"{}\"][\"nf\"])"); have=$(ls '$OUT'/{}/f_*.png 2>/dev/null | wc -l); if [ "$have" -ge "$n" ]; then echo skip {}; else node a_render.cjs {} '$OUT'/{} > '$OUT'/{}.log 2>&1; echo done {} $(ls '$OUT'/{}/f_*.png | wc -l)/$n; fi'
