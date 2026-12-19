export TMPDIR := $(CURDIR)/.tmp
export PYTHONDONTWRITEBYTECODE := 1
export OPENBLAS_NUM_THREADS := 1
.PHONY: all dirs models verify views motion bench album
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
	node render.cjs above plan taper entry sign side profile minase kanamori mirror mintDriver vanDriver before brake touch contact
	node render.cjs gap merge thanks1 off thanks2 pull parked vanLamps sedanLamps verge pass triangle pictogram plain driveBy front
	node render.cjs dent0 dent50 dent100 rear0 rear50 rear100

motion: dirs
	node render.cjs --motion
	python3 check_movie.py

bench: dirs
	node render.cjs --bench

album: dirs
	python3 album.py
	node review.cjs
