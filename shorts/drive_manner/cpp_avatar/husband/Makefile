CXXFLAGS := -std=c++17 -O2 -Wall -Wextra
.PHONY: all model portrait
all: model
.tmp/husband: main.cpp ../staff/src/*.h ../staff/src/tracks.inc ../staff/v2/*.h
	mkdir -p .tmp out
	$(CXX) $(CXXFLAGS) $< -o $@ -lpng
model: .tmp/husband
	@if test -f out/portrait.png; then cp out/portrait.png .tmp/thumb.png; else ffmpeg -v error -y -f lavfi -i color=s=32x32 -frames:v 1 .tmp/thumb.png; fi
	.tmp/husband
	python3 -B finish.py
portrait: model
	node ../../aori3d/render.cjs --portrait
	$(MAKE) model

.PHONY: schema verify
schema:
	python3 -B check.py
verify: schema
	node ../../aori3d/validate.cjs ../cpp_avatar/husband/out/husband_v1.vrm
