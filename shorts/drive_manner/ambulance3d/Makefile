.NOTPARALLEL:
.PHONY: all models check views motion verify
all: models check views motion verify

models:
	nice -n 10 python -B build.py

check:
	nice -n 10 node validate.cjs
	nice -n 10 node render.cjs --check

views:
	nice -n 10 node render.cjs

motion:
	nice -n 10 node render.cjs --motion

verify:
	nice -n 10 python -B verify.py
