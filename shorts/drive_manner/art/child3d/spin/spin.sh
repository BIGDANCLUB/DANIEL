#!/bin/bash
# Separate the frames of the three generated sheets, ordered clockwise from the back.
set -eu
cd "$(dirname "$0")"
mkdir -p body
unpack_sheet() {
  local sheet=$1 cols row frame i=0
  shift
  for frame in "$@"; do
    cols=$((i%4))
    row=$((i/4))
    convert "$sheet" -crop "384x508+$((cols*$(identify -format %w "$sheet")/4))+$((row*$(identify -format %h "$sheet")/2))" +repage "body/$frame.png"
    i=$((i+1))
  done
}
unpack_sheet keys.png 000 045 090 135 180 225 270 315
unpack_sheet mid1.png 015 030 060 075 105 120 150 165
unpack_sheet mid2.png 195 210 240 255 285 300 330 345
for dest in spin hat; do
  crop='scale=540:960:force_original_aspect_ratio=decrease:flags=lanczos,pad=540:960:(ow-iw)/2:(oh-ih)/2:white'
  if [ "$dest" = hat ]; then
    crop="crop=322:334:(iw-322)/2:0,$crop"
  fi
  ffmpeg -nostdin -loglevel error -y -threads 1 -framerate 4 -pattern_type glob -i 'body/*.png' \
    -filter_threads 1 -vf "$crop,setsar=1,loop=loop=2:size=24:start=0,settb=1/24,setpts=6*N,fps=24,tpad=stop_mode=clone:stop_duration=1" \
    -frames:v 432 -pix_fmt yuv420p -an -c:v libx264 -crf 14 -threads 2 -movflags +faststart "$dest.mp4"
done
