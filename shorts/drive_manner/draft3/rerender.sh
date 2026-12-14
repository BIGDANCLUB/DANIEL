#!/bin/bash
set -eu
cd "$(dirname "$0")"
mode=$1
shift
indices=$(python - "$mode" "$@" <<'PY'
import sys,json,math
edit='_b' if sys.argv[1].endswith('_b') else ''
shots=json.load(open('shots'+edit+'.json'))
cuts=json.load(open('cuts'+edit+'.json'))
fps=30 if sys.argv[1].startswith('final') else 15
for name in sys.argv[2:]:
    i=list(shots).index(name)
    end = min(math.ceil(cuts[i+1]*fps), round(cuts[-1]*fps))
    print(*range(math.ceil(cuts[i]*fps),end))
PY
)
mkdir -p .work/before_"$mode"
for i in $indices;do
  printf -v f '.work/%s/%04d.jpg' "$mode" "$i"
  if [ -e "$f" ]; then mv "$f" .work/before_"$mode"/; fi
done
node render.cjs "$mode" $indices
