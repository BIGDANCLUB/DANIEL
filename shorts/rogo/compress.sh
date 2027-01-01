#!/bin/bash
# 書き出した final.mp4 から、公開用（release.mp4・約83MB）と高画質版（hq.mp4・約300MB）を作る。bash compress.sh ep10
set -e
cd "$(dirname "$0")/$1"
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 final.mp4)
V=$(python3 -c "print(int(83e6*8/$D/1000-128))")k
Q=$(python3 -c "print(int(300e6*8/$D/1000-192))")k
P=$(mktemp -d)
ffmpeg -v error -y -i final.mp4 -c:v libx264 -preset medium -b:v $V -pass 1 -passlogfile $P/p -an -f mp4 /dev/null
ffmpeg -v error -y -i final.mp4 -c:v libx264 -preset medium -b:v $V -pass 2 -passlogfile $P/p -c:a aac -b:a 128k -movflags +faststart release.mp4
ffmpeg -v error -y -i final.mp4 -c:v libx264 -preset medium -b:v $Q -maxrate 6000k -bufsize 9000k -c:a aac -b:a 192k -movflags +faststart hq.mp4
rm -rf "$P"; ls -la release.mp4 hq.mp4; echo DONE
