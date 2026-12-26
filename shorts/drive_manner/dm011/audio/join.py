"""短く分けた録音を1本につなぐ（01・13・17b）。 → takes/番号_kirara_j{g,h}.wav"""
import wave,numpy as np
from polish import load,tight,R
for n,p,q in (('01','01p','01q'),('13','13p','13q'),('17b','17bp','17bq')):
    for k in 'gh':
        a,b=[tight(load(f'takes/{x}_kirara_{k}.wav')) for x in (p,q)]; g=lambda x:np.sqrt((x*x).mean())
        a=a*min(1.6,max(.6,g(b)/g(a))); y=np.concatenate([a,np.zeros(int(.07*R)),b]); y=y/np.abs(y).max()*.86
        with wave.open(f'takes/{n}_kirara_j{k}.wav','wb') as w: w.setparams((1,2,R,0,'NONE','')); w.writeframes((y*32767).astype('<i2').tobytes())
        print(n,k,round(len(y)/R,2))
