#!/bin/bash
# 冒頭（0〜40 秒）だけを 10 秒ずつ 4 つ同時に作り直し、chunk_00000 と chunk_00020 を差し替える。
cd "$(dirname "$0")/.."
export RENDER_FPS=30 RENDER_PRESET=fast RENDER_CRF=14
for a in 0 10 20 30; do b=$((a+10)); f=out/parts/range_$(printf %07.2f $a)_$(printf %07.2f $b).mp4
  [ -s "$f" ] && [ "$1" != redo ] || RENDER_QUERY="?samples=1&msaa=4&still=1&nologo=1&lo=$a&hi=$b&t=$a" python3 tools/render.py --range $a $b > out/open_$a.log 2>&1 & done; wait
for c in 0 20; do l=out/parts/l$c.txt; for a in $c $((c+10)); do echo "file 'range_$(printf %07.2f $a)_$(printf %07.2f $((a+10))).mp4'"; done > $l
  ffmpeg -v error -y -f concat -i $l -map 0:v -c copy out/chunks/chunk_$(printf %05d $c).mp4 || exit 1; done
echo OPENING_OK
