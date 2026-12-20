# Run from shorts/drive_manner/oneway3d
export TMPDIR := $(CURDIR)/.tmp
export XDG_CACHE_HOME := $(TMPDIR)/cache
export PYTHONDONTWRITEBYTECODE := 1
export OPENBLAS_NUM_THREADS := 2
.NOTPARALLEL:
.PHONY: all dirs models verify views motion bench album
all: models verify views motion bench album

dirs:
	mkdir -p .tmp/cache out/views

models: dirs
	python3 -B build.py
	python3 -B bicycle.py

verify: dirs
	node validate.cjs
	node render.cjs --check

views: dirs
	node render.cjs

motion: verify
	node render.cjs --motion

bench: dirs
	node render.cjs --bench

album: dirs
	node album.cjs
