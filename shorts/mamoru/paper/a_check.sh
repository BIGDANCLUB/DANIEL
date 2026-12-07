#!/bin/bash
# 全場面の確かめ：場面ごとに2コマだけ（3つずつ並べて書き出す）
cd "$(dirname "$0")"
export NODE_PATH=$(npm root -g)
printf "%s\n" "s10b_ear 15,45" "s12_face 30,100" \
 | xargs -P 3 -L 1 sh -c 'node a_render.cjs "$0" /home/user/frames/paperA/chk/"$0" "$1" > /home/user/frames/paperA/chk_"$0".log 2>&1; echo done $0'
