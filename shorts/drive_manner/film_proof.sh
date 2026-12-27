#!/usr/bin/env bash
# 全カットを1コマずつ書いて一覧にする： film_proof.sh dm015 出力.jpg [本数]
cd /home/user/DANIEL/shorts/drive_manner/$1/film; rm -rf .work/proof; mkdir -p .work/proof
F=($(python3 -c "
import json
for s in json.load(open('shots.json')): print(int((s['start']+(s['end']-s['start'])*.6)*15))")); n=${3:-2}; A=(); i=0; for f in "${F[@]}"; do A[$((i%n))]+=" $f"; i=$((i+1)); done
for k in $(seq 0 $((n-1))); do timeout 1200 node render.cjs proof ${A[$k]} > .work/p$k.log 2>&1 & done; wait; tail -qn1 .work/p?.log | cut -c1-200; python3 sheet.py .work/proof $2 15 170
