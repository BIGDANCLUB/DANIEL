# Run in cpp_avatar with make -f v2/Makefile
export TMPDIR := $(CURDIR)/.tmp
export XDG_CACHE_HOME := $(CURDIR)/.cache
export PYTHONDONTWRITEBYTECODE := 1
CXXFLAGS := -std=c++17 -O2 -Wall -Wextra
.PHONY: all model deps preview check vrm
all: model

.tmp/minase_v2: v2/*.cpp v2/*.h
	mkdir -p .tmp
	$(CXX) $(CXXFLAGS) v2/main.cpp -o $@ -lpng
model: .tmp/minase_v2
	mkdir -p out/v2 .tmp/v2 .tmp/v1
	./.tmp/minase_v2

deps: .cache/v2/.ready
.cache/v2/.ready: v2/Makefile
	mkdir -p .tmp
	npm install --prefix .cache/v2 --cache .cache/npm --no-audit --no-fund --ignore-scripts three@0.180.0 gltf-validator@2.0.0-dev.3.10 @pixiv/three-vrm@3.4.2
	touch $@
preview: model deps
	node v2/render.cjs final
	python3 v2/compare.py
check: model deps
	node v2/render.cjs validate
vrm: preview
	./.tmp/minase_v2 --vrm
	python3 v2/validate_vrm.py
	node v2/render.cjs vrm
	python3 v2/compare.py vrm
