# Run from cpp_avatar/kanamori. v1's output and intermediate files are read-only.
CXXFLAGS := -std=c++17 -O1 -Wall -Wextra
export TMPDIR := $(CURDIR)/.tmp/v2
export PYTHONDONTWRITEBYTECODE := 1
.NOTPARALLEL:
.PHONY: all model deps sketch check compare films time schema cast preview
all: compare check films preview time

.tmp/v2/kanamori: v2/main.cpp v2/*.h src/*.h
	mkdir -p .tmp/v2 out/v2
	$(CXX) $(CXXFLAGS) $< -o $@ -lpng

deps:
	@mkdir -p .tmp/v2 out/v2
	@$(MAKE) -s -f Makefile deps

out/kanamori_v2.glb: .tmp/v2/kanamori
	$<
.tmp/v2/thumb.png: out/kanamori_v2.glb v2/render.cjs v2/studio.mjs v2/faces.mjs ../v4/light.mjs | deps
	node v2/render.cjs thumb
out/kanamori_v2.vrm: .tmp/v2/kanamori .tmp/v2/thumb.png
	$< --vrm
model: out/kanamori_v2.glb out/kanamori_v2.vrm
sketch compare check films time cast: model
	node v2/render.cjs $@
schema: model
	python3 v2/schema.py

preview: model
	node v2/pack.cjs
	node v2/test-preview.cjs
