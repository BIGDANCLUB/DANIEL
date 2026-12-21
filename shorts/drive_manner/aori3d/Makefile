# Run from shorts/drive_manner/aori3d. See README.md for the existing project assets.
export TMPDIR := $(CURDIR)/.tmp
export XDG_CACHE_HOME := $(CURDIR)/.cache
export PYTHONDONTWRITEBYTECODE := 1
export PYTHONPATH := $(CURDIR)/../town3d/.cache/packages:$(PYTHONPATH)
export OPENBLAS_NUM_THREADS := 1
export OMP_NUM_THREADS ?= 3

.NOTPARALLEL:
.PHONY: all dirs deps model models verify views motion feeds resume encode album viewer review
all: models verify views album motion feeds review

dirs:
	mkdir -p .tmp .cache out/views

deps: dirs
	$(MAKE) -C ../cpp_avatar/staff deps
	$(MAKE) -C ../town3d sources

model: dirs
	python3 -B build.py

models: model
	$(MAKE) -C ../wagon3d model
	$(MAKE) -C ../cpp_avatar/husband portrait

verify: dirs
	$(MAKE) -C ../wagon3d geometry
	$(MAKE) -C ../cpp_avatar/husband schema
	node validate.cjs
	node render.cjs --check

views: dirs
	node render.cjs --proof
	node render.cjs

album: dirs
	node album.cjs

motion: dirs
	node render.cjs --motion

feeds: dirs
	node render.cjs --feeds

# Resume only if input geometry, motion, lighting and the edit are unchanged.
resume: dirs
	node render.cjs --motion --resume

encode: dirs
	python3 -B movie.py

viewer: dirs
	node render.cjs --viewer

review: dirs
	node test-review.cjs
