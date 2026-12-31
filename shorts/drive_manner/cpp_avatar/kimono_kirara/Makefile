export PYTHONDONTWRITEBYTECODE := 1
export TMPDIR := $(CURDIR)/work
export XDG_CACHE_HOME := $(CURDIR)/work
.NOTPARALLEL:
.PHONY: all model sheets verify clean
all: sheets verify
out work:
	mkdir -p $@
model: out work
	python build.py
sheets: model
	SCALE=1.25 node render.cjs
	python sheets.py
	python build.py
verify: work
	python verify.py
	node render.cjs check
clean:
	rm -rf work
