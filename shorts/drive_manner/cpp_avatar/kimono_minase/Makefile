export PYTHONDONTWRITEBYTECODE := 1
export TMPDIR := $(CURDIR)/work
export XDG_CACHE_HOME := $(CURDIR)/work
export XDG_CONFIG_HOME := $(CURDIR)/work
.NOTPARALLEL:
.PHONY: all model sheets verify clean
all: sheets verify
out work:
	mkdir -p $@
model: out work
	python3 build.py
sheets: model
	SCALE=1.5 node render.cjs
	python3 compose.py
	python3 build.py
verify: work
	python3 verify.py
	node render.cjs check
clean:
	rm -rf work
