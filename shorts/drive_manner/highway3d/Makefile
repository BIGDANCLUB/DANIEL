# Run in shorts/drive_manner/highway3d. Build and inspect the local files in sequence.
export TMPDIR := $(CURDIR)/.tmp
export PYTHONDONTWRITEBYTECODE := 1
export OPENBLAS_NUM_THREADS := 1
POLICE := ../cpp_avatar/police
.PHONY: all models verify views motion bench album dirs
.NOTPARALLEL:
all: models verify views bench motion album

dirs:
	mkdir -p .tmp out/views

models: dirs
	python3 road.py
	python3 fleet.py
	python3 props.py
	$(MAKE) -C $(POLICE) model

verify: dirs
	$(MAKE) -C $(POLICE) bones
	node validate.cjs
	node render.cjs --check

# The dashboard monitor and the officer's tablet use the dashcam still from scenes.
views: dirs
	node render.cjs --group=scenes
	node render.cjs --group=cars
	node render.cjs --group=parts
	node render.cjs --officer

bench: dirs
	node render.cjs --bench

motion: dirs
	test -f out/views/record.jpg || node render.cjs record
	node render.cjs --motion --officer
	node render.cjs --motion

album: dirs
	python3 album.py
