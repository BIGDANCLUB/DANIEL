export TMPDIR := $(CURDIR)/.tmp
export XDG_CACHE_HOME := $(CURDIR)/.cache
export NODE_COMPILE_CACHE := $(CURDIR)/.tmp/node-compile-cache
export PYTHONDONTWRITEBYTECODE := 1
CXXFLAGS := -std=c++17 -O2 -Wall -Wextra
.PHONY: all model preview check vrm deps viewer
all: model
.tmp/kanamori: src/main.cpp src/*.h
	mkdir -p .tmp out
	$(CXX) $(CXXFLAGS) $< -o $@ -lpng
model: .tmp/kanamori
	mkdir -p .tmp out
	$<
deps: .cache/v2/.ready
.cache/v2/.ready:
	mkdir -p .tmp
	npm install --prefix .cache/v2 --cache .cache/npm --no-audit --no-fund --ignore-scripts three@0.180.0 gltf-validator@2.0.0-dev.3.10 @pixiv/three-vrm@3.4.2
	touch $@
check: model deps
	node render.cjs validate
preview: model deps
	node render.cjs final
	python3 compare.py
vrm: preview
	.tmp/kanamori --vrm
	python3 validate_vrm.py
	node render.cjs vrm
	python3 compare.py vrm
	python3 make_viewer.py
	node test_viewer.cjs
viewer: deps
	python3 make_viewer.py
	node test_viewer.cjs
