#!/bin/bash
# ショートの 1080 を書き出す（12/2 ユーザー決定：YouTube のアプリで音源を付けてもエクスポートできる形）
# 59秒ちょうど・H.264 High 4.0・30fps・8Mbps（最大10M）・AAC 44.1kHz 128k
# 使い方：bash catmeme/tools/release_short.sh 161_nenmatsu_heijitsu
cd "$(dirname "$0")/.." || exit 1
for n in "$@"; do
  ffmpeg -nostdin -y -v error -i "out/short_$n.mp4" -t 59 -c:v libx264 -profile:v high -level 4.0 -pix_fmt yuv420p -r 30 -g 60 \
    -b:v 8M -maxrate 10M -bufsize 16M -c:a aac -ar 44100 -ac 2 -b:a 128k -movflags +faststart "release/short_$n.mp4" && echo "OK $n"
done
