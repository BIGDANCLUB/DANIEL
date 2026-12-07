#!/bin/bash
# 全場面の確かめ：場面ごとに2コマだけ（3つずつ並べて書き出す）
cd "$(dirname "$0")"
export NODE_PATH=$(npm root -g)
printf "%s\n" "s02_push 40,150" "s04b_other 30,90" "s05_door 30,70" "s06_twostep 60,100" "s07_stagger 25,50" "s08_crowd 40,70" "s09_bench 20,65" "s10_wall 50,130" "s10b_ear 15,45" "s10c_move 30,90" "s11_fall 50,140" "s12_face 30,100" "s13_loop 5,60" \
 | xargs -P 3 -L 1 sh -c 'node a_render.cjs "$0" /home/user/frames/paperA/chk/"$0" "$1" > /home/user/frames/paperA/chk_"$0".log 2>&1; echo done $0'
