# Run in cpp_avatar. The v3 sources are read-only shared geometry and animation.
CXXFLAGS := -std=c++17 -O1 -Wall -Wextra
export TMPDIR := $(CURDIR)/v5/.tmp
export XDG_CACHE_HOME := $(CURDIR)/v5/.cache
export PYTHONDONTWRITEBYTECODE := 1

# Keep the renderer, encoder and benchmark separate even with make -j.
.NOTPARALLEL:
.PHONY: all model deps sketch compare check schema films time preview test movies stage
all: test compare movies time
test: check films preview
	node v5/test-preview.cjs

v5/.tmp/minase: v5/*.cpp v5/*.h v3/*.h v3/*.inc
	mkdir -p v5/.tmp out/v5
	$(CXX) $(CXXFLAGS) v5/main.cpp -o $@ -lpng

deps:
	@mkdir -p v5/.tmp out/v5
	@node v5/deps.cjs

out/minase_v5.glb: v5/.tmp/minase
	mkdir -p out/v5
	./$<
v5/.tmp/thumb.png: out/minase_v5.glb v5/render.cjs v5/studio.mjs v5/light.mjs | deps
	node v5/render.cjs thumb
out/minase_v5.vrm: v5/.tmp/minase v5/.tmp/thumb.png
	./$< --vrm
model: out/minase_v5.glb out/minase_v5.vrm

sketch: model
	node v5/render.cjs sketch
check: model
	node v5/render.cjs check
schema: model
	python3 v5/schema.py
stage: | deps
	python3 v5/prepare.py
films: model stage
	node v5/render.cjs films
compare: model films
	node v5/render.cjs compare
movies: model
	node v5/render.cjs movies
preview: model
	node v5/pack.cjs
time: model stage
	node v5/render.cjs time
