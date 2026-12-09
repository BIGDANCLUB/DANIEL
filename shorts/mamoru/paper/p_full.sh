#!/bin/bash
# MM-003：全場面を書き出す（3つずつ）。そろっている場面はとばす。
cd "$(dirname "$0")"
export NODE_PATH=$(npm root -g) PAGE=p
OUT=${OUT:-/home/user/frames/mm003/full}
mkdir -p $OUT
printf "%s\n" s01_open s02_video s03_case s04_after s04b_arrest s06_why s07_video s07b_line s07c_check s08_money s08b_secret s09_hangup s09b_call s10_number s10b_bank s11_police s12_face s13_loop \
 | xargs -P 3 -I{} sh -c 'n=$(python3 -c "import json;print(json.load(open(\"p/timing.json\"))[\"{}\"][\"nf\"])"); have=$(ls '$OUT'/{}/f_*.png 2>/dev/null | wc -l); if [ "$have" -ge "$n" ]; then echo skip {}; else node a_render.cjs {} '$OUT'/{} > '$OUT'/{}.log 2>&1; echo done {} $(ls '$OUT'/{}/f_*.png | wc -l)/$n; fi'
