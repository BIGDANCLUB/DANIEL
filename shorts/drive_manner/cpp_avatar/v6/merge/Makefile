export TMPDIR := $(CURDIR)/.tmp
export XDG_CACHE_HOME := $(CURDIR)/.tmp/cache
export OPENBLAS_NUM_THREADS := 1
export OMP_NUM_THREADS := 1
export PYTHONDONTWRITEBYTECODE := 1
export LP_NUM_THREADS := 2
BODY := ../body
FACE ?= ../face_b/out/minase_v6_face_b.vrm
export FACE
# 髪を下げた後の背の高さ
export HEIGHT := 1.665
HEAD := $(FACE)
MODEL := out/minase_v6.vrm
BINARY := out/minase_v6.glb
BODY_SRC := $(wildcard $(BODY)/*.h $(BODY)/main.cpp ../../v3/*.h)
DATA := $(wildcard ../base_cc0/*.obj ../base_cc0/*.mh* ../base_cc0/targets/*.target)
.PHONY: all model compare check films jaw time video scan stage
all: model
model: $(MODEL) $(BINARY)
.tmp out:
	mkdir -p $@
$(MODEL): $(HEAD) $(BODY_SRC) $(DATA) $(BODY)/pack.cjs assemble.cjs clearance.cjs lengths.cjs satin.cjs jaw.cjs ../crown/lower_crown.py ../gather/gather.py ../cute/cute.py ../cute/iris.py ../angle/blend.py | .tmp out
	$(MAKE) -C $(BODY) .tmp/build
	node assemble.cjs
	node seam.cjs
	node identity.cjs
	# 髪の高さ（ユーザー決定②）。合体の最後に1回だけかける
	python3 ../crown/lower_crown.py $@ .tmp/crown.vrm 15 1.549 0.09
	# 目を寄せる①・髪をさらに8mm下げる・かわいい顔（2026-12-23 ユーザー）
	python3 ../gather/gather.py .tmp/crown.vrm .tmp/gather.vrm 3 0
	python3 ../crown/lower_crown.py .tmp/gather.vrm .tmp/low.vrm 8 1.549 0.03
	python3 ../cute/cute.py .tmp/low.vrm .tmp/cute.vrm
	# 正面と真横は①、斜めだけかわいい顔（morph slant。動画では angle.mjs で動かす）
	python3 ../angle/blend.py .tmp/gather.vrm .tmp/cute.vrm $@
	rm -f .tmp/crown.vrm .tmp/gather.vrm .tmp/low.vrm .tmp/cute.vrm
$(BINARY): $(MODEL) animation.cjs
	node animation.cjs
scan: $(MODEL)
	$(MAKE) -C $(BODY) .tmp/scan
	node $(BODY)/record.cjs v6
	cd $(BODY) && PROPS=.tmp/props-v6.json MODEL=../merge/$(MODEL) HAIR=1 REPORTS=../merge/out node motion.cjs
check: model scan
	node seam.cjs
	node $(BODY)/validate.cjs $(MODEL)
	node $(BODY)/validate.cjs $(BINARY)
	node $(BODY)/render.cjs check v6
	node $(BODY)/render.cjs check glb
	node playback.cjs
	node midpoints.cjs
	node elevation.cjs
	node $(BODY)/render.cjs fit v6
	node $(BODY)/render.cjs measure v6
compare: model
	node $(BODY)/render.cjs sheet v6 overview face body hands shoulder seated lower moves expressions light grip
stage:
	$(MAKE) -C $(BODY) stage
films: model stage
	node $(BODY)/render.cjs films v6
	$(MAKE) -C $(BODY) .tmp/scan
	node $(BODY)/film_scan.cjs v6
	node turns.cjs
	node $(BODY)/record.cjs v6
	node webbing.cjs
	node $(BODY)/render.cjs sheet v6 turns detail r1_r2
jaw: model
	node jaw_check.cjs
time: model stage
	node $(BODY)/render.cjs time v6 9
video: model
	node spin.cjs body
	node spin.cjs face
.PHONY: verify
verify:
	node verify.cjs
