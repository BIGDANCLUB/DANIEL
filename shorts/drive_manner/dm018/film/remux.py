"""映像はそのまま（.work/final/v.mp4）で、音だけ入れかえる。声を変えた時：polish.py → edit.py（時間割が変わらないことを確かめる）→ mix.py → remux.py"""
import json, re, subprocess
from pathlib import Path
s = open('finish.py').read(); i = s.index('def mux'); d = Path('.work/final'); T = json.load(open('shots.json'))[-1]['end']; out = Path('/home/user/out/drive_manner/dm018_draft1.mp4'); exec(s[i:s.index('\n', i)]); g = 0.
for _ in range(4):
    mux(g); L = subprocess.run(['ffmpeg', '-hide_banner', '-i', str(out), '-vn', '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr.split('Summary:')[-1]; I = float(re.search(r'I:\s+([-0-9.]+) LUFS', L)[1])
    if abs(I + 14) < .06: break
    g += (-14 - I) * .9
print(I, re.search(r'Peak:\s+([-0-9.]+)', L)[1])
