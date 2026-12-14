#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
target=/home/user/out/drive_manner
mkdir -p "$target"
duration=$(python3 -c "import json; print(json.load(open('cuts_b.json'))[-1])")
for i in $(seq 0 1763); do
    printf -v frame '.work/final_b/%04d.jpg' "$i"
    test -s "$frame" || { echo "Missing $frame"; exit 1; }
done
ffmpeg -nostdin -loglevel error -y -framerate 30 -i ".work/final_b/%04d.jpg" -i .work/mix.wav \
 -vf "scale=in_range=full:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p" \
 -colorspace bt709 -color_trc bt709 -color_primaries bt709 -c:v libx264 -preset veryfast -crf 15 \
 -c:a aac -ar 48000 -b:a 192k -t "$duration" -movflags +faststart \
 -metadata title='傷を嫌って ２台分とめる男' ".work/draft4_r3.mp4"
cp ".work/draft4_r3.mp4" "$target/draft4_r3.mp4"
