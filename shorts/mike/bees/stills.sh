#!/bin/bash
# stills.sh OUT "shot,u,u shot,u" "shot,u" ...   one process per argument, two at a time
cd "$(dirname "$0")"; out=$1; shift
export THREADS_N=${THREADS_N:-2}
printf '%s\n' "$@" | xargs -P 2 -I{} bash -c 'timeout 600 python3 look.py '"$out"' {} 2>&1 | grep -v "render  \|^Fra\|^Saved\|Time:\|^$" | tail -12'
