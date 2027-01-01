python3 - <<'P'
import glob,json
from concurrent.futures import ProcessPoolExecutor
from scan import one
F=sorted(glob.glob('takes/*_em[0-9]*.wav'))+sorted(f for n in('12','14','15','25','26') for f in glob.glob(f'takes/{n}_*_vp[0-9]*.wav'))
with ProcessPoolExecutor(3) as ex: R=list(ex.map(one,F,chunksize=4))
json.dump(R,open('scan_nat.json','w'),ensure_ascii=False); print(len(R))
P
python3 - <<'P'
# 抑揚の大きさ：声の高さの幅（半音）と、強さの幅
import glob,json,numpy as np,pyworld,wave
from polish import load,tight,R
from concurrent.futures import ProcessPoolExecutor
def f(p):
    x=tight(load(p),.12); f0,_=pyworld.harvest(x,R,f0_floor=60,f0_ceil=700,frame_period=10.); v=f0[f0>0]; e=np.sqrt(np.convolve(x*x,np.ones(480)/480,'same'))[::240]; e=e[e>e.max()*.05]
    return p,round(float(12*np.log2(np.percentile(v,95)/np.percentile(v,8))),1) if len(v)>8 else 0,round(float(20*np.log10(np.percentile(e,95)/np.percentile(e,20))),1),round(len(x)/R,2)
if __name__=='__main__':
    F=[r[0] for r in json.load(open('scan_nat.json'))]+[v[0] for v in json.load(open('/tmp/claude-0/s/472038201879/scratchpad/pick25_old.json')).values()]
    with ProcessPoolExecutor(3) as ex: json.dump({p:[a,b,c] for p,a,b,c in ex.map(f,F,chunksize=4)},open('range.json','w'))
P
python3 ../../rank.py 9 > rank_em.txt; rm -f yomi.json; python3 ../../yomi.py 9 > yomi_em.txt 2>&1; echo done
