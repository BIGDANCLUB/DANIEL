#!/bin/bash
# 全編を 20 秒ごとに 4 つ同時に書き出す。途中で止まっても、できた区間は飛ばして続きから。
cd "$(dirname "$0")/.."
export RENDER_FPS=30 RENDER_PRESET=fast RENDER_CRF=14 RENDER_QUERY="?samples=1&msaa=4&still=1&nologo=1"
for k in 0 1 2 3; do python3 tools/render.py --all --chunk 20 --part $k/4 > out/full_$k.log 2>&1 & done; wait
