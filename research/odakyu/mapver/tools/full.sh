#!/bin/bash
# 全編を 20 秒ごとに書き出す。途中で止まっても、できた区間は飛ばして続きから。
cd "$(dirname "$0")/.."
export RENDER_FPS=30 RENDER_PRESET=fast RENDER_CRF=14 RENDER_QUERY="?samples=1&msaa=4&still=1&nologo=1"
exec python3 tools/render.py --all --chunk 20 --part 0/1
