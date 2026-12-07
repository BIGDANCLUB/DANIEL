#!/bin/bash
# 全場面の確かめ：場面ごとに2コマだけ（3つずつ並べて書き出す）
cd "$(dirname "$0")"
export NODE_PATH=$(npm root -g)
printf "%s\n" "s01_open 20,100" "s05_door 40" "s08_crowd 40" "s10b_ear 15,45" "s10c_move 20,80" "s12_face 30,100" "s10_wall 60" "s04_choose 50" "s11_fall 140" \
 | xargs -P 3 -L 1 sh -c 'node a_render.cjs "$0" /home/user/frames/paperA/chk/"$0" "$1" > /home/user/frames/paperA/chk_"$0".log 2>&1; echo done $0'
