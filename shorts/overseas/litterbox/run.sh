#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
export TMPDIR="$PWD/../../../_work/overseas/litterbox" PYTHONDONTWRITEBYTECODE=1 OMP_THREAD_LIMIT=1 OPENBLAS_NUM_THREADS=1
python transcript.py
python progress.py
python film.py --resume --jobs 4 | tee -a "$TMPDIR/render.log"
python verify.py
python geometry.py
python sound.py > "$TMPDIR/sound.log"
python delivery.py --resume
python review.py
python progress.py
