.NOTPARALLEL:
.PHONY: model review test time thumb pair all
export TMPDIR := $(CURDIR)/.tmp
model: out/kanamori_v3.vrm
.tmp/build: *.cpp *.h ../kanamori/src/*.h ../kanamori/v2/*.h Makefile
	mkdir -p .tmp out/review
	sed -e 's|../src/|../../kanamori/src/|' -e 's|"face.h"|"../../kanamori/v2/face.h"|' -e 's/kanamori_v2/kanamori_v3/g;s/C++17 v2/C++17 v3/g;s|.tmp/v2/thumb.png|thumb.png|' -e 's/0.841,0.744,0.782/0.705,0.525,0.579/;s/0.733/0.56/;s/0.994/0.86/;s/0.011,0.027,0.183/0.018,0.019,0.089/' ../kanamori/v2/export.h > .tmp/export.h
	sed -n '/^void crest()/,/^} \/\/ namespace pompadour/{ /namespace pompadour/!p; }' ../kanamori/src/hair.h > .tmp/guides.h
	$(CXX) -std=c++17 -O1 -Wall -Wextra main.cpp -o $@ -lpng
out/kanamori_v3.vrm: .tmp/build thumb.png
	$<
review: model
	node render.cjs
test: model
	node check.cjs
	node render.cjs motion
time: model
	node render.cjs time
thumb: model
	node render.cjs thumb
	.tmp/build
pair: model
	node render.cjs pair
all: thumb review test time pair
