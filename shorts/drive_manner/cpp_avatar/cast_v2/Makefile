.NOTPARALLEL:
.PHONY: model review test time all prepare
export TMPDIR := $(CURDIR)/.tmp
export PYTHONDONTWRITEBYTECODE := 1
export OPENBLAS_NUM_THREADS := 1
CAST := police mob1 mob2 staff priest mob3 husband kowamote tokuda
model: prepare
	python3 build.py $(CAST)
prepare:
	mkdir -p .tmp out/review
review: prepare
	node render.cjs review $(CAST)
	node render.cjs hands $(CAST)
	node render.cjs solo $(CAST)
	node render.cjs all
test: prepare
	node check.cjs $(CAST)
	node render.cjs motion
time: prepare
	node render.cjs time $(CAST)
	node -e 'for (const name of process.argv.slice(1)) { const t=require("./out/review/"+name+"_time.json"); if(!(t.ratio<=1.30)) throw Error(name+" "+t.ratio) }' $(CAST)
all: model test time review
