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
NAME = minase_v6_face_a.vrm
.PHONY: model draft quick proof check matrix compare films integration bench fit-bench all
.PHONY: mouth eyelids raw-eyelids draft-mouth draft-eyelids draft-raw-eyelids
.PHONY: draft-quick draft-check draft-matrix draft-compare draft-films draft-integration draft-bench draft-fit-bench
model: out/$(NAME)
draft: .tmp/draft/$(NAME)
.tmp out .tmp/draft:
	mkdir -p .tmp/cache .tmp/draft out
.tmp/minase: main.cpp $(wildcard *.h ../../v3/*.h ../../v3/*.inc ../../v5eye/*.h) | .tmp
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
quick matrix compare mouth eyelids: model
	$(RUN) node render.cjs $@ $(ARGS)
raw-eyelids: model
	$(RUN) node render.cjs eyelids raw
proof: model
	$(RUN) node render.cjs proof '$(VIEWS)'
check: model
	$(RUN) node identity.cjs
	$(RUN) node render.cjs check
films: model .tmp/reference
	$(RUN) node render.cjs films
integration: model
	$(RUN) node compatibility.cjs
bench: model .tmp/staged
	$(RUN) node render.cjs bench $(SAMPLES)
fit-bench: integration .tmp/staged
	FACE_FIT=1 $(RUN) node render.cjs bench $(SAMPLES)
draft-films: .tmp/reference
draft-bench: .tmp/staged
draft-raw-eyelids: draft
	FACE_DRAFT=1 $(RUN) node render.cjs eyelids raw
draft-quick draft-compare draft-films draft-matrix draft-bench draft-mouth draft-eyelids: draft
	FACE_DRAFT=1 $(RUN) node render.cjs $(patsubst draft-%,%,$@) $(ARGS)
draft-check: draft
	FACE_DRAFT=1 $(RUN) node identity.cjs
	FACE_DRAFT=1 $(RUN) node render.cjs check
draft-integration: draft
	FACE_DRAFT=1 $(RUN) node compatibility.cjs
draft-fit-bench: draft-integration .tmp/staged
	FACE_FIT=1 FACE_DRAFT=1 $(RUN) node render.cjs bench $(SAMPLES)
# Keep the timing tests in separate commands, with no concurrent draws.
all: check compare films

.PHONY: motion draft-motion
motion: integration
	FACE_FIT=1 $(RUN) node render.cjs motion
draft-motion: draft-integration
	FACE_DRAFT=1 FACE_FIT=1 $(RUN) node render.cjs motion

# Each sweep uses one loader, one camera family and the same assembled VRM.
.PHONY: closure raw-closure draft-closure draft-raw-closure
VIEW ?= horizon
closure raw-closure: integration
	FACE_FIT=1 $(RUN) node render.cjs closure $(if $(findstring raw,$@),raw6,v6) $(VIEW)
draft-closure draft-raw-closure: draft-integration
	FACE_DRAFT=1 FACE_FIT=1 $(RUN) node render.cjs closure $(if $(findstring raw,$@),raw6,v6) $(VIEW)
