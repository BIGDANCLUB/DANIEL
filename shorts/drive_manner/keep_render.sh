#!/bin/bash
# 本番を最後まで書き出す。途中で止まったら、できたコマを残して続きから。 keep_render.sh dm019 [同時の数]
cd "$(dirname "$0")/$1/film"; for i in 1 2 3 4 5 6; do JOBS=${2:-2} ./make.sh final && exit 0; echo "やり直し $i"; sleep 5; done; exit 1
