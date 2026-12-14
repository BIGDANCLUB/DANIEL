#!/bin/bash
# An isolated movement test outside the story timeline.
set -euo pipefail
cd "$(dirname "$0")"
node render.cjs preview $(seq 900 922)
ffmpeg -nostdin -loglevel error -y -framerate 15 -start_number 900 -i ".work/preview/%04d.jpg" \
  -i .work/boarding.wav -t 1.533333333 -c:v libx264 -crf 15 -pix_fmt yuv420p -c:a aac -b:a 160k -movflags +faststart minase_boarding.mp4
