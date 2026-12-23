# Run here or with make -C v6/face_a. No output paths in the source trees.
CXXFLAGS := -std=c++17 -O1 -Wall -Wextra -Wpedantic -Wno-missing-field-initializers
export TMPDIR := $(CURDIR)/.tmp
export XDG_CACHE_HOME := $(TMPDIR)/cache
export PYTHONDONTWRITEBYTECODE := 1
export OPENBLAS_NUM_THREADS := 1
export OMP_NUM_THREADS := 1
export LP_NUM_THREADS := 2
CPUS ?= 2,3
RUN = taskset -c $(CPUS)
APPROVED = ../../out/minase_v5_A_approved.vrm
NAME = minase_v6_face_b.vrm
.PHONY: model draft quick proof check matrix compare films integration bench fit-bench all
.PHONY: mouth eyelids raw-eyelids draft-mouth draft-eyelids draft-raw-eyelids
.PHONY: draft-quick draft-check draft-matrix draft-compare draft-films draft-integration draft-bench draft-fit-bench
model: out/$(NAME)
draft: .tmp/draft/$(NAME)
.tmp out .tmp/draft:
	mkdir -p .tmp/cache .tmp/draft out
.tmp/minase: main.cpp $(wildcard *.h ../../v3/*.h ../../v3/*.inc src/*.h) | .tmp
	$(RUN) $(CXX) $(CXXFLAGS) $< -o $@ -lpng
.tmp/thumb.png: thumb.cjs $(APPROVED) | .tmp
	$(RUN) node $<
out/$(NAME): .tmp/minase .tmp/thumb.png | out
	$(RUN) ./$<
.tmp/draft/$(NAME): .tmp/minase .tmp/thumb.png | .tmp/draft
	$(RUN) ./$< --draft
.tmp/staged: stage.py | .tmp
	$(RUN) python3 -B stage.py
	touch $@
.tmp/reference: .tmp/staged films.cjs $(APPROVED)
	FACE_REFERENCE=1 $(RUN) node render.cjs films
	touch $@
