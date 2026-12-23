#!/bin/sh
# Run after mix.py [folder]: levels out/full.wav and out/voice.wav to -14 LUFS as out/*_n.wav (the files the film uses).
set -e; cd "${1:-$(dirname "$0")/out}"; L=loudnorm=I=-14:TP=-1.5:LRA=11
for f in full voice; do
  M=$(ffmpeg -hide_banner -i $f.wav -af $L:print_format=json -f null - 2>&1 | sed -n '/^{/,/^}/p' | python3 -c "import json,sys; m=json.load(sys.stdin); print('measured_I=%s:measured_TP=%s:measured_LRA=%s:measured_thresh=%s:offset=%s' % tuple(m[k] for k in ('input_i','input_tp','input_lra','input_thresh','target_offset')))")
  ffmpeg -y -loglevel error -i $f.wav -af "$L:$M" -ar 48000 ${f}_n.wav
done
