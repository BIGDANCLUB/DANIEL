# All writes stay here. Existing episode assets and the mob project are inputs.
export OPENBLAS_NUM_THREADS := 1
export OMP_NUM_THREADS := 2
export LP_NUM_THREADS := 2
export PYTHONDONTWRITEBYTECODE := 1
export TMPDIR := $(CURDIR)/.tmp
LIMIT := $(shell python3 -c 'import os; print("taskset -c "+",".join(map(str,sorted(os.sched_getaffinity(0))[-2:])) if hasattr(os,"sched_getaffinity") else "")')
.NOTPARALLEL:
.PHONY: all dirs models road vehicles watch verify views album motion encode resume review viewer test-viewer test-mobs
all: models verify views album motion review
dirs:
	mkdir -p out/views .tmp
models: road vehicles watch
road: dirs
	$(LIMIT) python3 roadset.py
vehicles: dirs
	$(LIMIT) python3 vehicles.py
watch: dirs
	$(LIMIT) python3 dial.py
verify: dirs
	$(LIMIT) node validate.cjs
	$(LIMIT) node render.cjs --check
views: dirs
	$(LIMIT) node render.cjs
album: dirs
	$(LIMIT) python3 review.py overview
motion: dirs
	$(LIMIT) node render.cjs --motion
resume: dirs
	$(LIMIT) node render.cjs --motion --resume
encode: dirs
	$(LIMIT) python3 review.py motion
review: dirs
	$(LIMIT) python3 review.py verify
viewer:
	$(LIMIT) python3 serve.py
test-viewer: dirs
	$(LIMIT) node test-viewer.cjs
test-mobs: dirs
	$(LIMIT) node render.cjs --check --mobs
	$(LIMIT) node render.cjs --quick --mobs mob1 mob2 mob3 blink1 blink2 blink3
