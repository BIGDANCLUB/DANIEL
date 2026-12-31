#!/bin/bash
# 全ショットを 12fps・720p で書き出す。途中で止まっても、同じコマンドで続きから再開できる。
cd "$(dirname "$0")/.."
B=${BLENDER:-/home/user/blender/blender-5.3.1-linux-x64/blender}
env SDL_AUDIODRIVER=dummy ALSOFT_DRIVERS=null "$B" -b -t 4 -P blender/render_shots.py -- --fps 12 --res 1280x720 --samples 24 2>&1 | grep --line-buffered -E "^RENDER|Error|Traceback" >> out/render.log
echo "DONE $(date -u +%FT%TZ)" >> out/render.log
