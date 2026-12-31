# All generated files, including the browser profile, stay inside shrine.
export PYTHONDONTWRITEBYTECODE := 1
export TMPDIR := $(CURDIR)/work
export XDG_CACHE_HOME := $(CURDIR)/work
.NOTPARALLEL:
.PHONY: all model sheets miko verify clean
all: sheets verify
NAMES = priest miko_a miko_b
miko: NAMES = miko_a miko_b
miko: sheets verify
work out:
	mkdir -p $@
model: work out
	python build.py $(NAMES)
sheets: model
	for name in priest miko_a miko_b; do SCALE=1.6 node render.cjs $$name || exit 1; done
	for name in miko_a miko_b; do SCALE=1.6 node render.cjs $$name faces || exit 1; done
	python sheets.py
	python build.py $(NAMES)
verify: work
	python -u verify.py
	for name in priest miko_a miko_b; do node render.cjs $$name fit || exit 1; done
clean:
	rm -rf work

.PHONY: miko-v2 verify-v2
miko-v2: work out
	for name in miko_a miko_b; do python3 miko.py $$name && SCALE=1.65 node render.cjs "$$name"_v2 || exit 1; done
	python3 v2_sheet.py
	python3 miko.py
	$(MAKE) verify-v2
verify-v2: work
	python3 verify_v2.py
	for name in miko_a_v2 miko_b_v2 priest; do node render.cjs $$name fit && node render.cjs $$name sweep 20 || exit 1; done
