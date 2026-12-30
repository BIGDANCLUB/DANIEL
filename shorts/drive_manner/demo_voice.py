"""声だけの試聴版：lines/ を 0.1 秒の間でつなぐ。 dmXXX/audio で python3 ../../demo_voice.py 出力.mp3 [番号:前の間 ...]"""
import json,subprocess,sys,wave
import numpy as np; sys.path.insert(0,".")
from polish import load,R
G={a.split(':')[0]:float(a.split(':')[1]) for a in sys.argv[2:]}; x=[np.zeros(int(.05*R))]; t=.05
for m in json.load(open('lines.json')):
    y=load(m['file']); e=np.sqrt((y**2).mean()); g=G.get(m['n'],.10); x+=[np.zeros(int(g*R)),y/e*.11]; t+=g+len(y)/R; print(m['n'],round(t,1),end=' ')
x=np.concatenate(x); x=np.tanh(x*1.1)/1.1; wave_=(np.clip(x,-1,1)*32767).astype('<i2').tobytes(); subprocess.run(['ffmpeg','-v','error','-y','-f','s16le','-ar',str(R),'-ac','1','-i','-','-af','loudnorm=I=-14:TP=-2','-ar','48000','-b:a','160k',sys.argv[1]],input=wave_); print('\n長さ',round(t,1))
