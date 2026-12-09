#!/bin/bash
# 全場面を順番に書き出す（すでにある画像はとばすので、止まっても続きから）。s03（巻き戻し）は合成で作る。
cd "$(dirname "$0")"
OUT=${OUT:-/home/user/frames/hakubacho}
for s in s01_open s02_push s04_choose s04b_other s05_door s06_twostep s07_stagger s08_crowd s09_bench s10_wall s10b_ear s10c_move s11_fall s12_face s13_loop; do
  echo "== $s $(date +%T)"
  python3 film.py $s $OUT/$s ${STEP:-1} 2>&1 | grep -E "Error|Traceback" | grep -v "strokes set empty"
done
echo "== all done $(date +%T)"
