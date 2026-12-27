"""選んだ録音の高低を直して fixed/ へ。 runfix.py picks.json"""
import json,sys,wave
import numpy as np
from concurrent.futures import ProcessPoolExecutor
from accfix import load,tight,fix,score,R
P=json.load(open(sys.argv[1])); W={m['n']:m['who'] for m in json.load(open('lines.json'))}
def job(a):
    n,(t,g,keep)=a; x=tight(load(f'takes/{n}_{W[n]}_{t}.wav')); s0=score(x,n)
    y=fix(x,n,g,keep) if g else x; y=y/np.abs(y).max()*.86; s1=score(y,n)
    with wave.open(f'fixed/{n}_{W[n]}.wav','wb') as o: o.setparams((1,2,R,0,'NONE','')); o.writeframes((y*32767).astype('<i2').tobytes())
    return n,t,[round(v,2) for v in s0[:3]],[round(v,2) for v in s1[:3]],round(len(y)/R,2)
if __name__=='__main__':
    with ProcessPoolExecutor(4) as ex:
        for r in ex.map(job,P.items()): print(*r)
