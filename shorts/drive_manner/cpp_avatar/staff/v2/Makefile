# From staff/ run make -f v2/Makefile <target>. Keep the v1 build separate.
CXXFLAGS := -std=c++17 -O2 -Wall -Wextra
export TMPDIR := $(CURDIR)/v2/.tmp
export XDG_CACHE_HOME := $(CURDIR)/.cache
export PYTHONDONTWRITEBYTECODE := 1
.NOTPARALLEL:
.PHONY: all model deps compare sketch check films time lineup stress preview schema
all: preview compare check films time
deps:
	mkdir -p v2/.tmp out/v2
	$(MAKE) -f Makefile deps
v2/.tmp/staff: v2/*.cpp v2/*.h src/*.h src/tracks.inc
	mkdir -p v2/.tmp
	$(CXX) $(CXXFLAGS) v2/main.cpp -o $@ -lpng
out/staff_v2.glb: v2/.tmp/staff v2/finish.cjs | deps
	cd v2 && .tmp/staff
	node v2/finish.cjs glb
v2/.tmp/thumb.png: out/staff_v2.glb v2/render.cjs v2/studio.mjs ../v4/light.mjs | deps
	node v2/render.cjs thumb
out/staff_v2.vrm: v2/.tmp/staff v2/.tmp/thumb.png v2/finish.cjs
	cd v2 && .tmp/staff --vrm
	node v2/finish.cjs vrm
model: out/staff_v2.glb out/staff_v2.vrm
sketch compare check films time lineup stress: model
	node v2/render.cjs $@
schema: model
	python3 v2/schema.py
preview: model
	node v2/pack.cjs
	node v2/test-preview.cjs
