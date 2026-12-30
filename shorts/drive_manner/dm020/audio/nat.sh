#!/bin/bash
cd "$(dirname "$0")"; P=gemini-2.5-pro-preview-tts; F=gemini-3.1-flash-tts-preview
python3 one.py nat_k1.json np $P 9 > takes/n1.log 2>&1 & python3 one.py nat_k2.json np $P 9 > takes/n2.log 2>&1 & python3 one.py nat_o.json np $P 6 > takes/n3.log 2>&1 & python3 one.py nat_o.json nf $F 5 > takes/n4.log 2>&1 & wait
tail -qn1 takes/n?.log; python3 - <<'P'
import glob,json
from concurrent.futures import ProcessPoolExecutor
from scan import one
F=sorted(glob.glob('takes/*_n[pf][0-9]*.wav'))
with ProcessPoolExecutor(4) as ex: R=list(ex.map(one,F,chunksize=4))
json.dump(R,open('scan_nat.json','w'),ensure_ascii=False); print(len(R),'本を測った')
P
