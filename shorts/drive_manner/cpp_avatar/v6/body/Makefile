CXXFLAGS := -std=c++17 -O1 -Wall -Wextra
export TMPDIR := $(CURDIR)/.tmp
export XDG_CACHE_HOME := $(CURDIR)/.tmp/cache
export OPENBLAS_NUM_THREADS := 1
export OMP_NUM_THREADS := 1
export PYTHONDONTWRITEBYTECODE := 1
export LP_NUM_THREADS := 2
BASE := ../base_cc0
INPUT := ../../out/minase_v5_r3.vrm
DATA := $(BASE)/base.obj $(BASE)/default.mhskel $(BASE)/default_weights.mhw $(wildcard $(BASE)/targets/*.target)
.PHONY: all model compare check films time stage
all: model
.tmp out:
	mkdir -p $@
.tmp/build: main.cpp $(wildcard *.h ../../v3/*.h) | .tmp
	$(CXX) $(CXXFLAGS) $< -o $@ -lpng
model: out/minase_v6_body.vrm
out/minase_v6_body.vrm: .tmp/build pack.cjs $(INPUT) $(DATA) | out
	node pack.cjs
.tmp/scan: scan.cpp | .tmp
	$(CXX) -std=c++17 -O3 -Wall -Wextra $< -o $@
.PHONY: scan
scan: model .tmp/scan
	node record.cjs
	PROPS=.tmp/props.json node motion.cjs
.PHONY: self
self: model .tmp/scan
	node record.cjs
	PROPS=.tmp/props.json SELF=8 node motion.cjs
	PROPS=.tmp/props.json SELF=16 node motion.cjs
	cp .tmp/self8.json .tmp/self16.json out/

# Reuse the local, installed Three/VRM stack and the film timing data.
stage: .tmp/films.ready
.tmp/films.ready: stage.py ../../../dm003/film/edit.py ../../../dm006/film/edit.py | .tmp
	python3 -B stage.py
	touch $@
compare: model
	node render.cjs sheet body
check: model scan
	node validate.cjs
	node render.cjs check body
	node render.cjs fit body
	node render.cjs measure body
films: model stage .tmp/scan
	node render.cjs films body
	node film_scan.cjs body
time: model stage
	node render.cjs time body 9
