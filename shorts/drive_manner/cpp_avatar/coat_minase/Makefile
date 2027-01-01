export PYTHONDONTWRITEBYTECODE := 1
export TMPDIR := $(CURDIR)/work
export XDG_CACHE_HOME := $(CURDIR)/work
export XDG_CONFIG_HOME := $(CURDIR)/work
.NOTPARALLEL:
.PHONY: all model verify review clean
all: model verify review
work:
	mkdir -p work
model: work
	mkdir -p out
	python3 build.py
verify: work
	python3 verify.py
	node render.cjs check
review: work
	mkdir -p out/review
	node render.cjs
clean:
	rm -rf work
