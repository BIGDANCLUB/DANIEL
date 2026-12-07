#!/bin/bash
# 全場面の確かめ：場面ごとに2コマだけ（3つずつ並べて書き出す）
cd "$(dirname "$0")"
export NODE_PATH=$(npm root -g)
printf "%s\n" "s02_push 150" "s05_door 30" "s07_stagger 50" "s08_crowd 40" "s10_wall 50" "s10b_ear 45" "s10c_move 30,90" "s11_fall 140" "s13_loop 5" \
 | xargs -P 3 -L 1 sh -c 'node a_render.cjs "$0" /home/user/frames/paperA/chk/"$0" "$1" > /home/user/frames/paperA/chk_"$0".log 2>&1; echo done $0'
