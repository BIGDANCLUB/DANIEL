#!/bin/bash
set -eu
cd "$(dirname "$0")"
mode=$1
shift
indices=$(python - "$mode" "$@" <<'PY'
import sys,json,math
shots=json.load(open('shots.json'))
cuts=json.load(open('cuts.json'))
fps=30 if sys.argv[1]=='final' else 15
for name in sys.argv[2:]:
    i=list(shots).index(name)
    print(*range(math.ceil(cuts[i]*fps),math.ceil(cuts[i+1]*fps)))
PY
)
mkdir -p .work/before_"$mode"
for i in $indices;do
  printf -v f '.work/%s/%04d.jpg' "$mode" "$i"
  if [ -e "$f" ]; then mv "$f" .work/before_"$mode"/; fi
done
node render.cjs "$mode" $indices
