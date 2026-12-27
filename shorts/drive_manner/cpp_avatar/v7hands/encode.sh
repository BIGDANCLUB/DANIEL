#!/bin/bash
set -eu
cd "$(dirname "$0")"
ffmpeg -hide_banner -loglevel warning -y -threads 2 -framerate 30 -i work/frame%03d.png -frames:v 240 -vf 'scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p' -colorspace bt709 -color_primaries bt709 -color_trc bt709 -an -c:v libx264 -threads 2 -crf 15 -preset medium -movflags +faststart out/motion.mp4
ffprobe -v error -show_entries stream=width,height,nb_frames,r_frame_rate,duration,codec_name -of json out/motion.mp4
