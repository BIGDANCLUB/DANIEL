export TMPDIR := $(CURDIR)/.tmp
export XDG_CACHE_HOME := $(CURDIR)/.cache
export NODE_COMPILE_CACHE := $(CURDIR)/.tmp/node-compile-cache
export PYTHONDONTWRITEBYTECODE := 1
CXXFLAGS := -std=c++17 -O2 -Wall -Wextra
.PHONY: all model deps quick preview verify viewer movie draft2 package
all: preview verify viewer
.tmp/staff: src/main.cpp src/*.h src/tracks.inc
	mkdir -p .tmp out
	$(CXX) $(CXXFLAGS) $< -o $@ -lpng
model: out/staff_v1.glb
out/staff_v1.glb: .tmp/staff
	mkdir -p .tmp out
	$<
deps: .cache/node_modules/three/package.json
.cache/node_modules/three/package.json:
	mkdir -p .tmp
	npm install --prefix .cache --cache .cache/npm --no-audit --no-fund --ignore-scripts three@0.180.0 gltf-validator@2.0.0-dev.3.10 @pixiv/three-vrm@3.4.2 esbuild@0.25.11 three-mesh-bvh@0.9.2
quick: model deps
	node render.cjs quick
out/staff_v1.vrm: out/staff_v1.glb render.cjs view.mjs | deps
	node render.cjs thumb
	.tmp/staff --vrm
out/height.json: out/staff_v1.vrm validate_vrm.py ../out/minase_v3.vrm ../kanamori/out/kanamori_v1.vrm
	python3 validate_vrm.py
preview: out/height.json
	node render.cjs final
	python3 sheets.py
verify: out/staff_v1.vrm
	python3 validate_vrm.py
	node render.cjs verify
	python3 audit.py
viewer: out/staff_v1.vrm
	node pack.cjs
	node test_viewer.cjs
movie: out/staff_v1.vrm
	node render.cjs movie
draft2: out/staff_v1.vrm
	node test_draft.cjs
	python3 draft_sheet.py
package:
	mkdir -p .tmp
	python3 package.py
