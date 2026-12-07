#!/bin/bash
# 全場面の確かめ：場面ごとに2コマだけ（3つずつ並べて書き出す）
cd "$(dirname "$0")"
export NODE_PATH=$(npm root -g)
printf "%s\n" "s01_open 40,100" "s02_push 40,170" "s07_stagger 25,40,70" "s09_bench 20,60" "s10b_ear 15,45,90" "s10c_move 20,80" "s11_fall 60" "s12_face 30,100" "s05_door 40" \
 | xargs -P 3 -L 1 sh -c 'node a_render.cjs "$0" /home/user/frames/paperA/chk/"$0" "$1" > /home/user/frames/paperA/chk_"$0".log 2>&1; echo done $0'
