#!/bin/bash
# 1本を書き出して、公開用（release/・1080）と確認用（720p）を作り、長さ・無音・音の大きさを調べる。
#   bash catmeme/tools/job_one.sh news_07_kome [確認用の置き場]
cd "$(dirname "$0")/.."
n=$1; S=${2:-/tmp}; mkdir -p out release "$S"
python3 $n.py 2>&1 | grep -E "^->|rror|Trace" | tail -3
f=out/$n.mp4; [ -s $f ] || { echo "書き出し失敗"; echo JOBEND; exit 1; }
echo "長さ $(ffprobe -v fatal -show_entries format=duration -of csv=p=0 $f)"
echo "無音 $(ffmpeg -nostdin -v info -i $f -af silencedetect=n=-45dB:d=0.6 -vn -f null - 2>&1 | grep -c silence_start)"
ffmpeg -nostdin -v fatal -y -i $f -c:v libx264 -preset medium -crf 23 -c:a aac -b:a 160k -af volume=-1.5dB -movflags +faststart release/$n.mp4
ffmpeg -nostdin -v fatal -y -i release/$n.mp4 -vf scale=1280:-2 -c:v libx264 -preset medium -crf 25 -c:a copy $S/${n}_720p.mp4
ffmpeg -nostdin -v info -i release/$n.mp4 -af ebur128=peak=true -vn -f null - 2>&1 | grep -E "^\s+I:|Peak:" | tail -2 | tr '\n' ' '; echo
ffmpeg -nostdin -v fatal -y -i release/$n.mp4 -vf "fps=1/7,scale=320:-1,tile=8x5" -frames:v 1 $S/${n}_strip.jpg
ls -la release/$n.mp4 | awk '{print "大きさ", $5}'
echo JOBEND
