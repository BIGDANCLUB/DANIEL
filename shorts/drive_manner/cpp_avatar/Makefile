export TMPDIR := $(CURDIR)/.tmp
export XDG_CACHE_HOME := $(CURDIR)/.cache
export PYTHONDONTWRITEBYTECODE := 1
CXXFLAGS := -std=c++17 -O2 -Wall -Wextra
.PHONY: all model deps preview check pose
all: model

.tmp/minase: src/main.cpp src/*.h
	mkdir -p .tmp
	$(CXX) $(CXXFLAGS) $< -o $@ -lpng
model: .tmp/minase
	mkdir -p out
	./.tmp/minase

deps: .cache/view/.ready
.cache/view/.ready: Makefile
	mkdir -p .tmp
	npm install --prefix .cache/view --cache .cache/npm --no-audit --no-fund --ignore-scripts three@0.180.0 gltf-validator@2.0.0-dev.3.10
	touch $@
preview: model deps
	node render.cjs
	python3 compare.py
check: model deps
	node render.cjs validate
pose: model deps
	node render.cjs test
