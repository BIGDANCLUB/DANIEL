# Run from cpp_avatar/v6/face or make -C v6/face.
CXXFLAGS := -std=c++17 -O1 -Wall -Wextra -Wpedantic -Wno-missing-field-initializers
export TMPDIR := $(CURDIR)/.tmp
export XDG_CACHE_HOME := $(TMPDIR)/cache
export PYTHONDONTWRITEBYTECODE := 1
export OPENBLAS_NUM_THREADS := 1
export OMP_NUM_THREADS := 1
export LP_NUM_THREADS := 2
# All subprocesses, including Chromium, inherit this CPU set.
CPUS ?= 2,3
RUN = taskset -c $(CPUS)
.PHONY: model quick proof check compare films bench matrix all
model: out/minase_v6_face.vrm
.tmp out .tmp/draft:
	mkdir -p .tmp/cache .tmp/draft out
.tmp/minase: main.cpp $(wildcard *.h ../../v3/*.h ../../v3/*.inc ../../v5/*.h) | .tmp
	$(RUN) $(CXX) $(CXXFLAGS) $< -o $@ -lpng
.tmp/thumb.png: thumb.cjs | .tmp
	$(RUN) node $<
out/minase_v6_face.vrm: .tmp/minase .tmp/thumb.png | out
	$(RUN) ./$<
quick: model
	$(RUN) node render.cjs quick
proof: model
	$(RUN) node render.cjs proof '$(VIEWS)'
check: model
	$(RUN) node render.cjs check
matrix: model
	$(RUN) node render.cjs matrix $(ARGS)
compare: model
	$(RUN) node render.cjs compare
.tmp/staged: stage.py | .tmp
	$(RUN) python3 -B stage.py
	touch $@
films: model .tmp/staged
	$(RUN) node render.cjs films
bench: model .tmp/staged
	$(RUN) node render.cjs bench
all: check compare films
.PHONY: draft draft-quick draft-check draft-compare draft-films draft-matrix draft-bench draft-review
draft: .tmp/draft/minase_v6_face.vrm
.tmp/draft/minase_v6_face.vrm: .tmp/minase .tmp/thumb.png | .tmp/draft
	$(RUN) ./$< --draft
draft-films draft-bench: .tmp/staged
draft-quick draft-check draft-compare draft-films draft-matrix draft-bench draft-review: draft
	FACE_DRAFT=1 $(RUN) node render.cjs $(patsubst draft-%,%,$@) $(ARGS)
