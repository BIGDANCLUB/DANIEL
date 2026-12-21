CXXFLAGS := -std=c++17 -O1 -Wall -Wextra
.PHONY: model all check views time movie deps viewer
.DELETE_ON_ERROR:
.NOTPARALLEL:
all: model views check time movie viewer

deps:
	cd .. && node v4/deps.cjs

.tmp/geometry.json: src/main.cpp src/*.h ../kanamori/src/*.h
	mkdir -p .tmp out
	$(CXX) $(CXXFLAGS) src/main.cpp -lpng -o .tmp/model
	.tmp/model

out/galmom_v1.glb: .tmp/geometry.json pack.mjs motion.mjs dependencies.cjs ../kanamori/out/poses.json ../../wagon3d/out/seats.json
	mkdir -p out
	node pack.mjs glb

.tmp/thumb.png: out/galmom_v1.glb studio.mjs set.mjs render.cjs ../v4/light.mjs
	node render.cjs thumb

out/galmom_v1.vrm: .tmp/thumb.png pack.mjs
	node pack.mjs vrm

model: out/galmom_v1.glb out/galmom_v1.vrm

views: model
	node render.cjs views

check: model
	python3 verify.py
	node render.cjs check

time: model
	node render.cjs time

movie: model
	node render.cjs movie

viewer: model
	node preview.cjs
	node test-viewer.cjs
