.NOTPARALLEL:
export PYTHONDONTWRITEBYTECODE := 1
export OMP_NUM_THREADS := 1
export OPENBLAS_NUM_THREADS := 1
export LP_NUM_THREADS := 2
export CHROMIUM_LAVAPIPE_THREADS := 2
CXXFLAGS := -std=c++17 -O2 -Wall -Wextra
.PHONY: all model verify check preview movie
all: model preview verify movie
.tmp/build: main.cpp *.h ../staff/v2/*.h ../staff/src/*.h ../staff/src/tracks.inc
	mkdir -p .tmp out
	$(CXX) $(CXXFLAGS) $< -o $@ -lpng
model: .tmp/build
	python3 finish.py
preview: 
	node render.cjs still
	python3 sheets.py
check:
	python3 check.py
	node verify.cjs
verify: check
	node render.cjs test
movie:
	node render.cjs movie
