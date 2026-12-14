# Run from shorts/drive_manner/town3d. Keep temporary data local.
export PYTHONDONTWRITEBYTECODE := 1
export TMPDIR := $(CURDIR)/.tmp
export XDG_CACHE_HOME := $(CURDIR)/.cache
export PIP_CACHE_DIR := $(CURDIR)/.cache/pip
export npm_config_cache := $(CURDIR)/.cache/npm
export PYTHONPATH := $(CURDIR)/.cache/packages:$(PYTHONPATH)

.PHONY: all setup runtime sources build verify views lot-views motion timer album
all: build
	$(MAKE) verify
	$(MAKE) views

setup:
	mkdir -p .tmp .cache out
	python -c "import embreex" 2>/dev/null || python -m pip install --no-deps --target .cache/packages embreex==4.4.0.post1

runtime:
	mkdir -p .tmp .cache
	@if [ ! -f ../cpp_avatar/.cache/view/node_modules/three/build/three.module.js ] || [ ! -f ../cpp_avatar/.cache/view/node_modules/gltf-validator/index.js ] || [ ! -f ../cpp_avatar/kanamori/.cache/v2/node_modules/@pixiv/three-vrm/lib/three-vrm.module.js ]; then \
	  if [ ! -f .cache/node_modules/@pixiv/three-vrm/lib/three-vrm.module.js ]; then \
	    npm install --no-audit --no-fund --no-save --ignore-scripts --prefix .cache three@0.180.0 @pixiv/three-vrm@3.4.2 gltf-validator@2.0.0-dev.3.10; \
	  fi; \
	fi

sources: setup
	python sources.py

build: sources
	python build.py

verify: setup runtime
	python verify.py
	node render.cjs validate

views: runtime
	node render.cjs final
	node album.cjs

album: runtime
	node album.cjs

lot-views: runtime
	node render.cjs lot

timer: setup
	python parking_print.py

# Uses lot_sign.jpg, lot_overhead.jpg, lot_turn.jpg and lot_keypad.jpg.
motion: runtime
	node render.cjs motion
	python motion.py
