# Run inside shorts/drive_manner/cars3d. Only the preview needs the HDR files.
export TMPDIR := $(CURDIR)/.tmp
export XDG_CACHE_HOME := $(CURDIR)/.cache
export PYTHONDONTWRITEBYTECODE := 1
export AO_RAYS ?= 256

.PHONY: all dirs models light validate preview sheets check
.NOTPARALLEL:
all: models preview

dirs:
	mkdir -p out/views .cache .tmp

models: dirs
	python3 cars.py

light: dirs
	python3 light.py

validate: dirs
	python3 verify.py
	node render.cjs van,kei_mint,kei_yellow validate

preview: light
	python3 verify.py
	node render.cjs
	$(MAKE) sheets
	python3 check.py

sheets: dirs
	node sheets.cjs

check: validate
	python3 check.py
