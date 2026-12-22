.NOTPARALLEL:
export PYTHONDONTWRITEBYTECODE := 1
export OMP_NUM_THREADS := 1
export OPENBLAS_NUM_THREADS := 1
export LP_NUM_THREADS := 2
export CHROMIUM_LAVAPIPE_THREADS := 2
CXXFLAGS := -std=c++17 -O2 -Wall -Wextra
# All work is sequential. Limit the browser and its child processes on Linux.
RUN := $(shell python3 -c 'import os; print("taskset -c " + ",".join(map(str,sorted(os.sched_getaffinity(0))[:2])) if hasattr(os,"sched_getaffinity") else "")')
.PHONY: all model verify check preview movie turn viewer stage cuts

all: model preview verify viewer movie turn
.tmp/build: main.cpp *.h ../staff/v2/*.h ../staff/src/*.h ../staff/src/tracks.inc
	mkdir -p .tmp out
	$(RUN) $(CXX) $(CXXFLAGS) $< -o $@ -lpng

model: .tmp/build
	$(RUN) python3 finish.py
	$(RUN) node render.cjs thumb
	$(RUN) python3 finish.py
preview:
	$(RUN) node render.cjs still
check:
	$(RUN) python3 check.py
	$(RUN) node verify.cjs
verify: check
	$(RUN) node render.cjs test
movie:
	$(RUN) node render.cjs movie
turn:
	$(RUN) node render.cjs turn
viewer:
	$(RUN) node pack.cjs
	$(RUN) node test-viewer.cjs
stage:
	$(RUN) node render.cjs stage
cuts:
	$(RUN) node render.cjs cuts
