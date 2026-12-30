"""選んだ録音（pick2.json：番号 → [ファイル, 速さ]）を本番の声にする。間をつめ、声の速さを少しだけ上げる（高さは変えない）。lines/ と lines.json へ。
dmXXX/audio で：python3 ../../build_voice.py"""
import json,subprocess,sys,wave
import numpy as np
sys.path.insert(0,'.'); from polish import load,tight,R
KEEP=float(sys.argv[1]) if len(sys.argv)>1 else .16      # 「、」の間は残す
P=json.load(open('pick2.json')); J=json.load(open('lines.json')); tot=0
for m in J:
    f,q=P[m['n'].lstrip('0')][:2]; x=tight(load(f),KEEP)
    if abs(q-1)>.01: x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar',str(R),'-ac','1','-i','-','-af',f'atempo={q:.4f}','-f','f32le','-'],input=x.astype('<f4').tobytes(),capture_output=True).stdout,'<f4').astype(float)
    x=x/np.abs(x).max()*.86
    with wave.open(m['file'],'wb') as o: o.setparams((1,2,R,0,'NONE','')); o.writeframes((x*32767).astype('<i2').tobytes())
    m['sec']=round(len(x)/R,3); m['take']=f; tot+=m['sec']; print(m['n'],f.split('_')[-1][:-4],q,m['sec'],end=' / ')
json.dump(J,open('lines.json','w'),ensure_ascii=False,indent=1); print('\n合計',round(tot,2))
