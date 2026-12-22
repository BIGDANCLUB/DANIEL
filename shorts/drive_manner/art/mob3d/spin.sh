#!/bin/bash
# Each full row is a half turn. Hold each drawing 18 frames at 24 fps.
set -eu
cd "$(dirname "$0")"
for d in mob{1,2,3}/spin; do
  (
    cd "$d"
    ffmpeg -nostdin -v error -y -threads 1 -i sheet.png -filter_threads 1 \
      -vf "pad=1776:888:0:0:white,untile=4x2,scale=720:720:flags=lanczos,setsar=1,pad=720:960:0:120:white,loop=loop=2:size=8:start=0,settb=1/24,setpts=18*N/(24*TB),fps=24,tpad=stop_mode=clone:stop_duration=1" \
      -frames:v 432 -pix_fmt yuv420p -an -c:v libx264 -preset veryfast -crf 15 -threads 2 -movflags +faststart spin.mp4
    ffprobe -v error -show_entries stream=width,height,nb_frames,duration -of csv spin.mp4
  )
done
