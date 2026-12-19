# Run in cpp_avatar. The v3 sources are read-only shared geometry and animation.
CXXFLAGS := -std=c++17 -O1 -Wall -Wextra
export TMPDIR := $(CURDIR)/v4/.tmp
export XDG_CACHE_HOME := $(CURDIR)/v4/.cache
export PYTHONDONTWRITEBYTECODE := 1

# Avoid measuring while other browsers render comparisons, even with make -j.
.NOTPARALLEL:
.PHONY: all model deps sketch compare check films time preview test
all: compare test time
test: check films preview
	node v4/test-preview.cjs

v4/.tmp/minase: v4/*.cpp v4/*.h v3/*.h v3/*.inc
	mkdir -p v4/.tmp out/v4
	$(CXX) $(CXXFLAGS) v4/main.cpp -o $@ -lpng

deps:
	@mkdir -p v4/.tmp out/v4
	@node v4/deps.cjs

out/minase_v4.glb: v4/.tmp/minase
	mkdir -p out/v4
	./$<
v4/.tmp/thumb.png: out/minase_v4.glb v4/render.cjs v4/studio.mjs v4/light.mjs | deps
	node v4/render.cjs thumb
out/minase_v4.vrm: v4/.tmp/minase v4/.tmp/thumb.png
	./$< --vrm
model: out/minase_v4.glb out/minase_v4.vrm
sketch: model
	node v4/render.cjs sketch
compare: model
	node v4/render.cjs compare
check: model
	node v4/render.cjs check
films: model
	node v4/render.cjs films
time: model
	node v4/render.cjs time
preview: model
	node v4/pack.cjs

.PHONY: schema
schema: model
	python3 v4/schema.py
