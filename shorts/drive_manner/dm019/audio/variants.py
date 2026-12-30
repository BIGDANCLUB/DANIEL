"""高さの線を、辞典へ少しずつ寄せた版を作って比べる。 variants.py 番号:録音 ...  → fixed/番号_録音_k残す割合.wav"""
import sys,json,wave,glob,warnings; warnings.filterwarnings('ignore')
import numpy as np
from concurrent.futures import ProcessPoolExecutor
from accfix import load,tight,fix,score,R
W={m['n']:m['who'] for m in json.load(open('lines.json'))}
def job(a):
    n,t,keep=a; x=tight(load(f'takes/{n}_{W[n]}_{t}.wav'),.10)
    try:
        y=x if keep==1 else fix(x,n,1.35,keep); y=y/np.abs(y).max()*.86; s=score(y,n); f=f'fixed/{n}_{t}_k{int(keep*100):03d}.wav'
        with wave.open(f,'wb') as o: o.setparams((1,2,R,0,'NONE','')); o.writeframes((y*32767).astype('<i2').tobytes())
        return f,round(s[0],2),round(s[1],2),round(s[2],1)
    except Exception as e: return f'{n}_{t} {keep}',str(e)[:60],0,0
if __name__=='__main__':
    J=[(*a.split(':'),k) for a in sys.argv[1:] for k in(1,.6,.35,.1)]
    with ProcessPoolExecutor(4) as ex: R_=list(ex.map(job,J))
    json.dump(R_,open('fixed/list.json','w'),ensure_ascii=False)
