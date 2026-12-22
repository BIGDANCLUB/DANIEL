"""確定 WAV の読点・句点に対応する無音の末尾を検出する。音声自体は変更しない。"""
import json
import re
import wave
from pathlib import Path
import numpy as np

root = Path(__file__).resolve().parents[1]
out = root/'out'
lines = [l for s in json.loads((out/'timeline.json').read_text('utf-8'))['scenes'] for l in s['lines']]
timings = {}
for line in lines:
    uid, text = line['id'], line['text']
    with wave.open(str(out/'voice'/(uid+'.wav'))) as f:
        step = f.getframerate() // 200
        x = np.frombuffer(f.readframes(f.getnframes()), '<i2').astype(float)
    e = np.abs(x[:len(x)//step*step].reshape(-1,step)).max(axis=1)
    a,b = np.flatnonzero(np.diff(np.r_[0,(e<85)*1,0])==1),np.flatnonzero(np.diff(np.r_[0,(e<85)*1,0])==-1)
    spans = [(int(j-i)*5,int(j)*5) for i,j in zip(a,b) if i>5 and j<len(e)-5 and j-i>=18]
    cuts = [m.end() for m in re.finditer('[、。]',text[:-1])]
    best = sorted(sorted(spans,reverse=True)[:len(cuts)],key=lambda p:p[1])
    if len(best)!=len(cuts) or any(n<150 for n,_ in best) or len([n for n,_ in spans if n>=180])!=len(cuts):
        print(uid, text, spans)
    timings[uid] = [round(len(x)*1000/(step*200)), [[k,ms] for k,(_,ms) in zip(cuts,best)]]
    if uid in ['R-6','0-1','0-3']: print(uid, timings[uid], spans)
(root/'graphics/src/pauses.js').write_text('// tools/tokaido_voice.py で取得。音声長と [文字位置, 再開位置 ms]。\nexport const pauses={\n'+
    ',\n'.join(f"  '{k}':{json.dumps(v,separators=(',',':'))}" for k,v in timings.items())+'\n};\n',encoding='utf-8')
