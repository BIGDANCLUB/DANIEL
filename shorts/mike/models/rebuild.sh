#!/usr/bin/env bash
# From a checkout with the original CC0 data and portrait references.
set -euo pipefail
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 PYTHONDONTWRITEBYTECODE=1
out="$(realpath -m ../../../_work/mike/models)"
tmp="$out/tmp"
mkdir -p "$tmp"
export XDG_CACHE_HOME="$tmp/cache" XDG_CONFIG_HOME="$tmp/config"
export PYTHONPATH="$out/.deps${PYTHONPATH:+:$PYTHONPATH}"
if ! python -c "import scipy" 2>/dev/null; then
  python -m pip install --no-cache-dir --no-deps --target "$out/.deps" scipy==1.18.1
fi
python -c 'import bpy,cv2,numpy,scipy,PIL'
g++ -O3 -shared -fPIC raster.cpp -o "$tmp/raster.so"
python solve.py
python -c 'import solve; solve.audit()'
python bake.py
python build.py
python validate.py
if [[ ${1:-} == --checks ]]; then
  python fit.py
  python girth.py
  python arms.py
  python cloth_check.py
  python haircheck.py emily loose
  python haircheck.py mike emily
  python tone.py
  python sheets.py cast looks poses
  python scene.py bench
  python scene.py draft sequence
  python scene.py final
  for actor in mike emily; do
    python turn.py "$actor" 0 240
    python turn.py "$actor"
    python media_check.py "$actor"
  done
fi
