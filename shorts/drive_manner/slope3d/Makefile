# Run from shorts/drive_manner/slope3d. Source assets remain read-only.
export TMPDIR := $(CURDIR)/.tmp
export PYTHONDONTWRITEBYTECODE := 1
export OPENBLAS_NUM_THREADS := 1
.PHONY: all models verify views motion bench album dirs
.NOTPARALLEL:
all: models verify views motion bench album

dirs:
	mkdir -p .tmp out/views

models: dirs
	python3 build.py

verify: dirs
	node validate.cjs
	node render.cjs --check

views: dirs
	node render.cjs

motion: dirs
	node render.cjs --motion
	python3 check_movie.py

bench: dirs
	node render.cjs --bench

album: dirs
	node album.cjs
