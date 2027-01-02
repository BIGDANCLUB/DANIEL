import json,subprocess,sys,glob,re,numpy as np,pyworld as pw
from concurrent.futures import ProcessPoolExecutor as P
def f0(f):
    x=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',f,'-ar','24000','-ac','1','-f','s16le','-']),'<i2').astype(float)/32768
    e=np.sqrt(np.convolve(x*x,np.ones(480)/480,'same')); a=np.flatnonzero(e>e.max()*.05); x=x[a[0]:a[-1]]; p,t=pw.harvest(x,24000,60,700); v=p[p>0]
    return f,round(len(x)/24000,2),[round(float(np.percentile(v,q))) for q in (10,50,90)],round(float(np.mean(v<110)),2)
if __name__=='__main__':
    F=sorted(sum([glob.glob(a) for a in sys.argv[1:]],[]))
    with P(4) as e: R=list(e.map(f0,F))
    json.dump(R,open('f0.json','w'))
    for r in R: print(r[0].split('/')[-1][:-4],*r[1:])
