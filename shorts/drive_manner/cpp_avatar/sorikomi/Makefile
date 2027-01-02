.NOTPARALLEL:
.PHONY: model test review turn all
export TMPDIR := $(CURDIR)/.tmp
export LP_NUM_THREADS := 2
export OMP_NUM_THREADS := 1
model: out/sorikomi_v1.vrm
.tmp/build: *.cpp *.h ../kanamori/src/*.h ../kanamori/v2/face.h ../kanamori/v2/export.h ../kanamori_v3/detail.h Makefile
	mkdir -p .tmp out/review
	sed -e 's|../src/|../../kanamori/src/|' -e 's|"face.h"|"../../kanamori/v2/face.h"|' -e 's/kanamori_v2/sorikomi_v1/g;s/Kanamori/Sorikomi/g;s|out/sorikomi_v1.vrm|.tmp/model.vrm|;s|.tmp/v2/thumb.png|thumb.png|' -e 's/0.841,0.744,0.782/0.705,0.525,0.579/;s/0.733/0.56/;s/0.994/0.86/;s/0.011,0.027,0.183/0.018,0.019,0.089/' ../kanamori/v2/export.h > .tmp/export.h
	$(CXX) -std=c++17 -O1 -Wall -Wextra main.cpp -o $@ -lpng
out/sorikomi_v1.vrm: .tmp/build thumb.png finish.py check.cjs
	.tmp/build
	python3 -B finish.py
	SORIKOMI_PREVIEW=1 node check.cjs
	mv .tmp/preview.vrm $@
	mv .tmp/checks.json out/review/checks.json
test: model
	node check.cjs
	node render.cjs test
review: model
	node render.cjs review
	node render.cjs drive
	node render.cjs plain
turn: model
	node render.cjs turn
all: test review turn
