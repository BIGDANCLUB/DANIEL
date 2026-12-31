#!/bin/bash
# 自然な録音 → アクセントを測る。 record_nat.sh dm021
cd "$(dirname "$0")/$1/audio"; P=gemini-2.5-pro-preview-tts; F=gemini-3.1-flash-tts-preview
python3 one.py nat_kana.json nf $F 7 > takes/k.log 2>&1 & python3 one.py nat_kana.json np $P 8 > takes/kp.log 2>&1 & python3 one.py nat_mina.json np $P 8 > takes/m.log 2>&1 & python3 one.py nat_oth.json np $P 5 > takes/o.log 2>&1 & python3 one.py nat_oth.json nf $F 4 > takes/f.log 2>&1 & wait; tail -qn1 takes/*.log
python3 - <<'P'
import glob,json
from concurrent.futures import ProcessPoolExecutor
from scan import one
F=sorted(glob.glob('takes/*_n[pf][0-9]*.wav'))
with ProcessPoolExecutor(2) as ex: R=list(ex.map(one,F,chunksize=4))
json.dump(R,open('scan_nat.json','w'),ensure_ascii=False); print(len(R),'本を測った')
P
