# From cpp_avatar/police. Keep v1's executable, thumbnail and outputs independent.
CXXFLAGS := -std=c++17 -O1 -Wall -Wextra -iquote ../staff/src
export TMPDIR := $(CURDIR)/v2/.tmp
export PYTHONDONTWRITEBYTECODE := 1
.NOTPARALLEL:
.PHONY: all deps model sketch compare check films time preview
all: compare check films preview time

deps:
	@mkdir -p v2/.tmp out/v2
	@$(MAKE) -C ../staff deps

v2/.tmp/police: v2/main.cpp v2/*.h src/*.h src/tracks.inc ../staff/src/*.h
	mkdir -p v2/.tmp out/v2
	$(CXX) $(CXXFLAGS) $< -o $@ -lpng
out/police_v2.glb: v2/.tmp/police v2/pack.cjs ../out/minase_v4.vrm
	cd v2 && .tmp/police
	node v2/pack.cjs glb
v2/.tmp/thumb.png: out/police_v2.glb v2/render.cjs v2/studio.mjs ../v4/light.mjs | deps
	node v2/render.cjs thumb
out/police_v2.vrm: v2/.tmp/police v2/.tmp/thumb.png v2/pack.cjs ../out/minase_v4.vrm
	cd v2 && .tmp/police --vrm
	node v2/pack.cjs vrm
model: out/police_v2.glb out/police_v2.vrm
sketch compare films time: model
	node v2/render.cjs $@
check: model
	python3 v2/check.py
	node v2/render.cjs check
preview: model | deps
	node v2/build-preview.cjs
	node v2/test-preview.cjs
