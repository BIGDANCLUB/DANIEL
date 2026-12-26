CXXFLAGS := -std=c++17 -O1 -Wall -Wextra
.DEFAULT_GOAL := all
.PHONY: model all check views movie deps
.DELETE_ON_ERROR:
.NOTPARALLEL:
all: model views check movie
deps:
	node dependencies.cjs
.tmp/geometry.json: src/main.cpp src/*.h ../kanamori/src/*.h
	mkdir -p .tmp out
	$(CXX) $(CXXFLAGS) src/main.cpp -lpng -o .tmp/model
	.tmp/model
model: .tmp/geometry.json
	node pack.mjs glb
	node render.cjs thumb
	node pack.mjs vrm
views: model
	node render.cjs views
check: model
	python3 verify.py
	node render.cjs check
movie: model
	node render.cjs movie
