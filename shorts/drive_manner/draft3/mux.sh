#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
target=/home/user/out/drive_manner
mkdir -p "$target"
case "${1:-preview}" in
 preview) mode=preview; fps=15; name=draft3_preview;;
 final) mode=final; fps=30; name=draft3;;
 final_b) mode=final_b; fps=30; name=draft3b;;
 *) exit 2;;
esac
duration=$(python -c "import json; print(json.load(open('cuts.json'))[-1])")
frames=$(python -c "print(round($duration*$fps))")
for ((i=0;i<frames;i++)); do
 printf -v f '.work/%s/%04d.jpg' "$mode" "$i"
 test -s "$f" || { echo "Missing $f"; exit 1; }
done
audio=( -i .work/mix.wav -map 0:v -map 1:a )
codec=( -c:a aac -ar 48000 -b:a 192k )
if [[ $mode == final_b && -s "$target/draft3.mp4" ]]; then
 audio=( -i "$target/draft3.mp4" -map 0:v -map 1:a )
 codec=( -c:a copy )
fi
ffmpeg -nostdin -loglevel error -y -framerate "$fps" -start_number 0 -i ".work/$mode/%04d.jpg" "${audio[@]}" \
 -vf "scale=in_range=full:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p" \
 -colorspace bt709 -color_trc bt709 -color_primaries bt709 -c:v libx264 -preset veryfast -crf 15 \
 "${codec[@]}" -t "$duration" -movflags +faststart \
 -metadata title='傷を嫌って ２台分とめる男' ".work/$name.mp4"
cp ".work/$name.mp4" "$target/$name.mp4"
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,duration,nb_frames -of compact "$target/$name.mp4"
ffmpeg -hide_banner -i "$target/$name.mp4" -vn -af ebur128=peak=true -f null - 2>&1 | tail -14
