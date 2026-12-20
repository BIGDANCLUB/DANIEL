CXXFLAGS := -std=c++17 -O1 -Wall -Wextra
export PYTHONDONTWRITEBYTECODE := 1
.NOTPARALLEL:
.PHONY: all model views check movie
all: views check movie

.tmp/base.glb: src/main.cpp src/*.h ../kanamori/src/*.h ../kanamori/v2/face.h ../kanamori/v2/eyes.h
	mkdir -p .tmp out
	$(CXX) $(CXXFLAGS) src/main.cpp -lpng -o .tmp/model
	.tmp/model

out/kowamote_v1.glb: .tmp/base.glb pack.mjs motion.mjs ../kanamori/out/poses.json ../../merge3d/out/luxury_seats.json
	node pack.mjs glb
.tmp/thumb.png: out/kowamote_v1.glb views.mjs
	node ../../merge3d/proof.cjs man thumb
out/kowamote_v1.vrm: .tmp/thumb.png pack.mjs
	node pack.mjs vrm
model: out/kowamote_v1.glb out/kowamote_v1.vrm
views: model
	node ../../merge3d/proof.cjs man
check: model
	python3 verify.py
	node validate.cjs
	node ../../merge3d/proof.cjs man verify
movie: model
	node ../../merge3d/proof.cjs man movie
