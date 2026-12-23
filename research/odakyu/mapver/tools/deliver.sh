#!/bin/bash
# つなぎ（finish.py）→ 投稿用 1080p（400MB 以下）→ 検査。結果は out/deliver.log
cd "$(dirname "$0")/.."; D=out/deliver; mkdir -p $D; F=out/final.mp4; U="$D/小田急線_投稿用1080p.mp4"
python3 tools/finish.py || exit 1
E="-c:v libx264 -preset medium -b:v 9M -maxrate 14M -bufsize 20M -pix_fmt yuv420p -an -threads 2"
ffmpeg -v error -nostdin -y -i $F -frames:v 4800 $E $D/a.mp4 & ffmpeg -v error -nostdin -y -ss 160 -i $F $E $D/b.mp4 & wait
printf "file 'a.mp4'\nfile 'b.mp4'\n" > $D/l.txt
ffmpeg -v error -nostdin -y -f concat -i $D/l.txt -i $F -map 0:v -map 1:a -c copy -movflags +faststart "$U" || exit 1
ffprobe -v error -show_entries stream=codec_name,width,nb_frames,duration -show_entries format=size -of compact "$U"
for r in "0 113" "112 113" "224 111"; do set -- $r; ffmpeg -v info -nostdin -nostats -ss $1 -t $2 -i "$U" -vf "scale=480:-2,blackdetect=d=0.1:pic_th=0.98,freezedetect=n=0.0003:d=0.7" -f null - > $D/scan_$1.log 2>&1 & done; wait
grep -hE "black_start|freeze_|Invalid|error" $D/scan_*.log; for t in 60 159 180 330; do ffmpeg -v info -nostdin -ss $t -t 2 -i "$U" -ss $t -t 2 -i $F -lavfi ssim -f null - 2>&1 | grep -oE "All:.*"; done
echo DELIVER_OK
