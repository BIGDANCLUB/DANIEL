export TMPDIR := $(CURDIR)/.tmp
export PYTHONDONTWRITEBYTECODE := 1
CXXFLAGS := -std=c++17 -O2 -Wall -Wextra -iquote ../staff/src
.PHONY: all model preview bones verify motion
.NOTPARALLEL:
all: preview verify
.tmp/police: src/main.cpp src/*.h src/tracks.inc ../staff/src/*.h
	mkdir -p .tmp out
	$(CXX) $(CXXFLAGS) $< -o $@ -lpng
out/police_v1.glb: .tmp/police
	mkdir -p out
	$<
out/police_v1.vrm: out/police_v1.glb shots.mjs player.mjs
	cd ../../highway3d && node render.cjs cop_thumb
	.tmp/police --vrm
model: out/police_v1.vrm
preview: model
	cd ../../highway3d && node render.cjs --officer
bones: model
	python3 validate.py
verify: bones
	cd ../../highway3d && node validate.cjs --officer
motion: model
	cd ../../highway3d && (test -f out/views/record.jpg || node render.cjs record)
	cd ../../highway3d && node render.cjs --motion --officer
