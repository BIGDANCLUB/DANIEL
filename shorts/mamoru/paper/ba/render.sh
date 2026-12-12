#!/usr/bin/env bash
# bash ba/render.sh check | full [場面名...]
set -euo pipefail
cd "$(dirname "$0")/.."
export PAGE=ba NODE_PATH="$(npm root -g)" TMPDIR="$PWD/../../../_work"
mode=$1
shift
case "$mode" in
  check) export DEST="$TMPDIR/test" ;;
  full) export DEST="$TMPDIR/frames" ;;
  *) exit 1 ;;
esac
mkdir -p "$DEST"
python3 -B - "$mode" "$@" <<'PY' | xargs -P 3 -n 2 bash -ec '
  echo "start $1"
  node a_render.cjs "$1" "$DEST/$1" "${2%all}" > "$DEST/$1.log" 2>&1 || { cat "$DEST/$1.log"; exit 1; }
  echo "done $1"
' --
import json, sys
scenes = json.load(open('ba/timing.json'))
for sc in sys.argv[2:] or scenes:
    if sc == 'rewind':
        continue
    n=scenes[sc]['nf']
    print(sc, f'1,{n//2},{n}' if sys.argv[1]=='check' else 'all')
PY
