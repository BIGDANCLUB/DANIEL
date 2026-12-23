#!/bin/sh
# Joins the map frames (LAYER=3d), the overlay frames (LAYER=ui) and the sound into one film.
#   sh compose.sh <map frames dir> <overlay frames dir> <sound.wav> <out.mp4> [frames per second, 60]
set -e; F=${5:-60}
ffmpeg -y -loglevel error -framerate "$F" -i "$1/f_%06d.jpg" -framerate "$F" -i "$2/f_%06d.png" -i "$3" \
  -filter_complex "[0:v]scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv444p[a];[1:v]scale=out_color_matrix=bt709:out_range=tv,format=yuva444p[b];[a][b]overlay=format=yuv444:shortest=1,format=yuv420p[v]" \
  -map "[v]" -map 2:a -c:v libx264 -preset medium -crf 17 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -c:a aac -b:a 192k -movflags +faststart -shortest "$4"
