#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
export TMPDIR="$PWD/../../../_work/overseas/goldfish_v2" PYTHONDONTWRITEBYTECODE=1 OMP_THREAD_LIMIT=1 OPENBLAS_NUM_THREADS=1
df -h /home/user
python transcript.py
python film.py --resume --jobs 4 | tee -a "$TMPDIR/render.log"
python verify.py
python repeat.py
sha256sum --quiet -c "$TMPDIR/inputs.sha256"
python delivery.py --resume
python review.py
python budget.py
python audit_v2.py
