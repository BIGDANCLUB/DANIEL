# Run from shorts/drive_manner/wagon3d
export TMPDIR := $(CURDIR)/.tmp
export XDG_CACHE_HOME := $(CURDIR)/.cache
export PYTHONDONTWRITEBYTECODE := 1
export OPENBLAS_NUM_THREADS := 1
export OMP_NUM_THREADS ?= 3
export AO_RAYS ?= 256

.NOTPARALLEL:
.PHONY: all dirs model geometry verify views
all: model verify

dirs:
	mkdir -p .tmp .cache out/views

model: dirs
	python3 -B build.py

geometry: dirs
	python3 -B geometry_check.py

verify: geometry
	node ../aori3d/validate.cjs ../wagon3d/out/galmom_wagon.glb

views: dirs
	node ../aori3d/render.cjs --proof
