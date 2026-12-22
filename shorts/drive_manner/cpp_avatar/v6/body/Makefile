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
	node motion.cjs

# Reuse the local, installed Three/VRM stack and the film timing data.
stage: .tmp/films.ready
.tmp/films.ready: stage.py ../../../dm003/film/edit.py ../../../dm006/film/edit.py | .tmp
	python3 -B stage.py
	touch $@
compare: model
	node render.cjs sheet body
check: model .tmp/scan
	node validate.cjs
	node render.cjs check body
	node motion.cjs
	node render.cjs fit body
films: model stage
	node render.cjs films body
time: model stage
	node render.cjs time body 9
