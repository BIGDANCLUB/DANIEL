.NOTPARALLEL:
.DELETE_ON_ERROR:
.PHONY: model all review test time thumb
export TMPDIR := $(CURDIR)/.tmp
export PYTHONDONTWRITEBYTECODE := 1
SRC := ../galmom/src
model: .tmp/geometry.json pack.py $(wildcard *thumb.png) ../galmom/out/galmom_v1.vrm ../kimono_kirara/out/kirara_kimono_v1.vrm
	python3 pack.py

.tmp/geometry.json: main.cpp *.h $(SRC)/*.h ../kanamori/src/*.h Makefile
	mkdir -p .tmp out/review
	sed -n '/^    void roots()/,/^};/ { /^};/!p; }' $(SRC)/hair.h > .tmp/guides.h
	$(CXX) -std=c++17 -O1 -Wall -Wextra -I$(SRC) main.cpp -lpng -o .tmp/build
	.tmp/build

review: model
	node render.cjs
test: model
	node check.cjs
	node render.cjs motion
time: model
	node render.cjs time
thumb: model
	node render.cjs thumb
	python3 pack.py
all: thumb review test time
