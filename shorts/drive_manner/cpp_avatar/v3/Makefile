# Run from cpp_avatar. All work products and downloads stay in v3/ and out/v3/.
export TMPDIR := $(CURDIR)/v3/.tmp
export XDG_CACHE_HOME := $(CURDIR)/v3/.cache
export PYTHONDONTWRITEBYTECODE := 1
CXXFLAGS := -std=c++17 -O1 -Wall -Wextra
.PHONY: all model deps preview test movies package
all: test movies
v3/.tmp/minase: v3/*.cpp v3/*.h v3/*.inc
	mkdir -p v3/.tmp
	$(CXX) $(CXXFLAGS) v3/main.cpp -o $@ -lpng
model: v3/.tmp/minase
	mkdir -p out/v3
	./v3/.tmp/minase
deps: v3/.cache/.ready
v3/.cache/.ready: v3/Makefile
	mkdir -p v3/.tmp
	npm install --prefix v3/.cache --cache v3/.cache/npm --no-audit --no-fund --ignore-scripts three@0.180.0 gltf-validator@2.0.0-dev.3.10 @pixiv/three-vrm@3.4.2 three-mesh-bvh@0.9.2 esbuild@0.25.11
	touch $@
preview: model deps
	node v3/render.cjs final
	python3 v3/sheets.py
	./v3/.tmp/minase --vrm
	python3 v3/validate_vrm.py
	node v3/render.cjs vrm
	node v3/pack.cjs
package: deps
	node v3/pack.cjs
	node v3/check_preview.cjs
test: preview
	node v3/check_preview.cjs
	node v3/render.cjs test
	node v3/render.cjs test --vrm
	python3 v3/check.py
movies: model deps
	node v3/render.cjs movie
	python3 v3/check.py --movies
